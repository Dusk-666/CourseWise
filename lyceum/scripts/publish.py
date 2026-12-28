"""Build local, standalone course readers and an optional time-boxed study plan."""
from pathlib import Path
import json,sys,re,html
T=Path(__file__).resolve().parents[1]/'templates'
def template(f):return (T/f).read_text(encoding='utf-8-sig')
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def validate(course):
 if not re.fullmatch(r'[\w -]+',course['id']) or not re.fullmatch(r'[\w ()（）&·+-]+',course['name']) or course['name'] in ('从这里开始','每日计划'):raise ValueError('请检查课程 ID 和名称')
 if len(course['vols'])!=4:raise ValueError('需要入门、补充、练习、复习四卷')
 for v in course['vols']:
  if not v:raise ValueError('每卷至少一个章节')
  for ch,pages in v:
   if not pages:raise ValueError(ch+' 没有内容')
   for t,b,s,*_ in pages:
    if not t or not b:raise ValueError(ch+' 缺少标题或正文')
    for row in b:
     if row[0] not in ('p','h','eq','code','tip','warn','ref','table','flow','q','lab'):raise ValueError(str(row))
     if row[0]=='lab' and row[1] not in ('os','crypto','ml','metric','addr','adc','cloud','uptime','pwm'):raise ValueError('请先实现并验证实验 '+row[1])
def render(plan,books):
 src=template('reader.html')
 if len(plan['days'])!=len(plan['labels']) or not plan['days']:raise ValueError('请核对天数与标题')
 if not plan['id']:raise ValueError('计划需要唯一 ID')
 for day in plan['days']:
  if sum(t['minutes'] for t in day)!=plan['minutes']:raise ValueError('请核对每日预算')
  for t in day:
   if not all(t.get(k) for k in ('title','hint','course','question','answer','recall')) or t['minutes']<=0:raise ValueError('任务信息不完整')
   if plan.get('compiled'):
    if not isinstance(t.get('pages'),list):raise ValueError('缺少任务页')
    for page in t['pages']:
     if not page.get('title') or not page.get('blocks'):raise ValueError('发现空白页')
    continue
   t['pages']=[]
   for ref in t.get('refs',[]):
    pg,*more=ref if isinstance(ref,list) else [ref]
    pp=books[t['course']]
    if not all(1<=r<=len(pp) for r in [pg,*more]):raise ValueError('引用页不存在')
    t['pages'].append(dict(title=pp[pg-1][0],blocks=pp[pg-1][1],more=[pp[r-1][1] for r in more],ref=pg))
 shared='function inline'+src.split('function inline')[1].split('function go(')[0]+'function settings'+src.split('function settings')[1].split("$('menu').onclick")[0]
 return template('plan.html').replace('__TIME__',template('time.js')).replace('__STYLE__',src.split('<style>')[1].split('</style>')[0]).replace('__SHARED__',shared).replace('__LABS__',template('labs.js')).replace('__PLAN__',dump(plan))
def publish(courses,out,plan=None):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 shelf=[];pages={};files={}
 if not courses or len(set(c['id'] for c in courses))!=len(courses):raise ValueError('课程缺失或 ID 重复')
 for d in courses:
  validate(d)
  name=d['name']
  if name in pages:raise ValueError('课程名称重复')
  for k in ('related','original','sources'):d.setdefault(k,[])
  d.setdefault('scope','请按材料清单核对本课范围。')
  pages[name]=[p for v in d['vols'] for g,ps in v for p in ps]
  shelf.append([name,d['en'],d['id'],pages[name][0][0],[sum(len(ps) for _,ps in v) for v in d['vols']]])
  files[name+'.html']=template('reader.html').replace('__NAME__',html.escape(name)).replace('__LABS__',template('labs.js')).replace('__DATA__',dump(d))
 if plan:files['每日计划.html']=render(plan,pages)
 link='<a href="每日计划.html" style="background:#dfede2"><em>☀</em><div><b>'+html.escape(plan['title'])+'</b><p>只看当天任务，完整教材随时查阅</p></div><span>去学习 →</span></a>' if plan else ''
 files['从这里开始.html']=template('index.html').replace('<nav>',link+'<nav>').replace('__DATA__',dump(shelf))
 for name,s in files.items():(out/name).write_text(s,encoding='utf8')
if __name__=='__main__':
 a=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
 publish(a['courses'],sys.argv[2],a.get('plan'))
