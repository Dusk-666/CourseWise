"""Small per-turn teaching context and incremental local PDF cache."""
import argparse, hashlib, logging, sys, re, unicodedata
from pathlib import Path
import home
import weakness

CORE=Path(__file__).resolve().parents[1]/'references'/'core.md'
MODES=('concept','method','naming','formula','derive','answer','correct','bridge')

LESSONS={
    'concept': ('concepts','先让人遇到难题，从一次尝试中发现下一步。'),
    'method': ('concepts','带学生亲自走一轮，比较选择带来的结果。'),
    'naming': ('math','学生用日常话能讲清了，再给正式名字。'),
    'formula': ('math','先填数字，再将能变的位置换成符号。'),
    'derive': ('math','解释为什么想到这一步，再衔接推导和实际含义。'),
    'bridge': ('concepts','兑现上次的问题，让答案引出新困难。'),
    'answer': ('dialogue','先直答，不替学生发言，再接回原题。'),
    'correct': ('dialogue','指出哪一步成立，换个例子让分歧看得见。'),
}

def example(d,a):
    mode=a.mode or d.get('lesson_mode','concept')
    kind,focus=LESSONS.get(mode,LESSONS['concept'])
    print('完整范课开始 · 只学讲法和排版，不照搬案例、经历或篇幅。')
    print(CORE.with_name('class-'+kind+'.md').read_text('utf-8-sig').strip())
    print('完整范课结束 · 以下才是当前课堂。',focus)

def finish_turn():
    print('发出前默查：接住问题、兑现上次承诺了吗？重要一步能看懂为什么吗？是否一两句一段，公式有前因后果？检查原文、双语、图和计算。把密集长段改写成自然短段，删掉报页和重复总结。只发课堂内容。')

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()

def scan(d):
    if not d.get('source'): raise ValueError('档案缺少 source')
    root=Path(d['source']).expanduser().resolve(strict=True)
    files=root.rglob('*') if root.is_dir() else [root]
    return {f.relative_to(root if root.is_dir() else root.parent).as_posix():(f,digest(f))
            for f in files if f.suffix.lower()=='.pdf' and f.is_file()}

def build(cache,files):
    import pypdf
    logging.getLogger('pypdf').setLevel(logging.ERROR)
    cache.mkdir(parents=True,exist_ok=True)
    total=hits=errors=check=0
    manifest={}
    for name,(path,h) in sorted(files.items()):
        dest=cache/(h+'.json')
        if dest.is_file():
            hits+=1
            info=home.read(dest)
        else:
            try:
                reader=pypdf.PdfReader(path)
                pages=[]
                for page in reader.pages:
                    try: txt=page.extract_text() or ''
                    except Exception: txt=''
                    pages.append(txt.strip())
                if not pages or digest(path)!=h: raise ValueError('空文件或正在变化')
                info={'pages':pages,'inspect':[i for i,t in enumerate(pages,1)
                       if len(t)<60 or '\ufffd' in t or '(cid:' in t]}
                home.save(dest,info)
            except Exception as e:
                print(name,'需人工核对',str(e)[:100])
                errors+=1
                continue
        total+=len(info['pages'])
        check+=len(info['inspect'])
        manifest[name]=dict(hash=h,count=len(info['pages']),inspect=info['inspect'])
    old=home.read(cache/'index.json',{})
    pending=cache/'review.json'
    home.save(pending,sorted(set(home.read(pending,[]))|set(changes(files,old))))
    home.save(cache/'index.json',manifest)
    print(f'{len(manifest)} PDF / {total} 页，复用 {hits}，新解析 {len(manifest)-hits}，失败 {errors}，建议优先看原图 {check} 页')
    if errors: raise SystemExit(1)

def changes(files,idx):
    return sorted(k for k in files.keys()|idx.keys()
                  if files.get(k,(None,None))[1]!=idx.get(k,{}).get('hash'))

def checkpoint(d,a):
    advancing=any(v is not None for v in (a.last,a.question,a.goal,a.finish))
    previous=d.get('question')
    if a.answered:
        d.pop('question',None)
    elif advancing and previous and previous!=a.question:
        # Carry unresolved questions across chapter changes and interruptions.
        a.defer.append(previous)
    if advancing:
        for field in ('last','question','goal','lesson_mode','next'):
            d.pop(field,None)
    if a.mode and a.mode not in ('answer','correct'):
        d['lesson_mode']=a.mode
    for field in ('last','question','goal'):
        if getattr(a,field):
            d[field]=getattr(a,field)
    if a.rejoin or a.finish is not None:
        d.pop('return_to',None)
    for key in ('resume','case','next','return_to'):
        value=getattr(a,key)
        if value is not None: d[key]=value
    weakness.update(d,a)
    for k,add,remove in [('pending',a.defer,a.resolved),
                         ('covered',a.cover,[])]:
        if add or remove:
            d[k]=list(dict.fromkeys(x for x in d.get(k,[])+add if x not in remove))
    if a.finish is not None:
        if not 0<=a.finish<len(d['route']): raise ValueError('章节号越界')
        title=d['route'][a.finish]
        if title not in d['done']: d['done'].append(title)
    home.validate(d)
    home.save(home.file(a.id),d)
    weakness.sync(a.id,d)
    print('已保存',d['resume'])

def brief(d,a):
    print(CORE.read_text('utf-8-sig').strip())
    example(d,a)
    if d.get('question'): print('先回答或接住学生对上次问题的回答：',d['question'])
    route=d['route']
    n=a.chapter if a.chapter is not None else next((i for i,x in enumerate(route) if x not in d['done']),len(route))
    if not 0<=n<=len(route): raise ValueError('章节号越界')
    title=route[n] if n<len(route) else '全课核对'
    print(d['title'],d.get('status','核对备课状态'),f'第{n}章' if n<len(route) else '',title)
    profile=home.read(home.PROFILE,{})
    print('基础', ' '.join(k+'='+profile.get(k,'未选') for k in d['requires']))
    for key,label in [('case','沿用案例'),('last','刚讲到'),
                      ('goal','带学生发现'),('return_to','插问后回到')]:
        if d.get(key): print(label,d[key])
    for key,label in [('weak','薄弱'),('pending','待回讲')]:
        items=d.get(key,[])
        if items:
            if key=='weak':
                visible=items if a.all else items[-4:]
                print(label,'；'.join(weakness.summary(d,x) for x in visible))
            else:
                print(label,'；'.join(items))
            if key=='weak' and not a.all and len(items)>4: print('另有',len(items)-4,'项，加 --all')
    if a.all or n==0: print('路线',' / '.join(route))
    print('以下仅供教师核对，勿按此顺序或逐页朗读')
    for key in ('resume','next'):
        if d.get(key): print(d[key])
    for item in d.get('map',[]):
        if not a.all and item.get('chapter')!=title: continue
        ref=item['ref']+' · '+item['topic']
        covered=ref in d.get('covered',[])
        if not covered or a.all:
            print('已讲' if covered else '待讲',ref,item.get('depth',''),item.get('terms',''))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['index','turn','find','pages','list','save','reviewed'])
    p.add_argument('id')
    p.add_argument('query',nargs='?')
    for key in ('chapter','finish'): p.add_argument('--'+key,type=int)
    for key in ('case','resume','return-to','next','pdf','span','last','question','goal'): p.add_argument('--'+key)
    p.add_argument('--mode',choices=MODES)
    p.add_argument('--rate',nargs=3,action='append',default=[],metavar=('TOPIC','STARS','EVIDENCE'))
    p.add_argument('--answered',action='store_true')
    p.add_argument('--rejoin',action='store_true')
    for key in ('weak','understood','defer','resolved','cover'): p.add_argument('--'+key,action='append',default=[])
    p.add_argument('--all',action='store_true')
    a=p.parse_args()
    d=home.read(home.file(a.id))
    if not d: raise ValueError('请先用 home.py list 查找课程')
    if a.action=='save': return checkpoint(d,a)
    if a.action=='turn':
        weakness.sync(a.id,d)
        brief(d,a)
        try:
            return materials(d,a)
        finally:
            finish_turn()
    return materials(d,a)

def materials(d,a):
    if a.action=='turn' and not d.get('source'): return
    cache=home.ROOT/'pdf-cache'/a.id
    files=scan(d)
    if a.action=='index': return build(cache,files)
    idx=home.read(cache/'index.json',{})
    dirty=changes(files,idx)
    pending=home.read(cache/'review.json',[])
    if a.action=='reviewed':
        if dirty or not idx or not d.get('map') or '预览' in d.get('status',''):
            raise ValueError('请先完成备课、更新状态并核对映射')
        home.save(cache/'review.json',[])
        return
    if pending and a.action in ('turn','list'):
        print('待人工核对映射',len(pending), pending if a.all or a.action=='list' else pending[:2])
    if dirty: print('PDF 索引待更新，运行 index 再核对映射',len(dirty),dirty[:3])
    if a.action=='turn' and not a.pdf: return
    if dirty: raise ValueError('拒绝读取过期缓存')
    if a.action=='list':
        for name,x in idx.items(): print(name,x['count'],'页，优先核对',x['inspect'])
        return
    if a.pdf and a.pdf not in idx: raise ValueError('请用 list 确认相对文件名')
    if a.action=='find' and not a.query: p.error('find 需要关键词')
    if a.action!='find' and not (a.pdf and a.span): p.error('需要 --pdf 和 --span')
    hits=0
    for name,x in idx.items():
        if a.pdf and a.pdf!=name: continue
        pages=home.read(cache/(x['hash']+'.json'))['pages']
        if a.action=='find':
            for i,t in enumerate(pages,1):
                s=' '.join(unicodedata.normalize('NFKC',t).split())
                pos=s.casefold().find(a.query.casefold())
                if pos>=0:
                    hits+=1
                    if hits<=8 or a.all: print(name,i,s[max(0,pos-25):pos+90])
        else:
            if not re.fullmatch(r'\d+(-\d+)?',a.span): raise ValueError('页范围示例 8-12')
            parts=a.span.split('-')
            lo,hi=int(parts[0]),int(parts[-1])
            if not 1<=lo<=hi<=len(pages): raise ValueError('PDF 实际页码越界')
            for i in range(lo,hi+1):
                print(name,i,'需看原页' if i in x['inspect'] else '',pages[i-1])
    if a.action=='find': print('共',hits,'页')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    try: main()
    except (OSError,ValueError,ImportError) as e: sys.exit(str(e))
