from pathlib import Path
import os, tempfile, subprocess, sys, json

base=Path(__file__).resolve().parent
script=Path(sys.argv[1]) if len(sys.argv)>1 else base/'lyceum'/'scripts'
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject

def pdf(path, label):
    writer = PdfWriter()
    font = DictionaryObject({NameObject(k): NameObject(v) for k,v in
        [('/Type','/Font'),('/Subtype','/Type1'),('/BaseFont','/Helvetica')]})
    for i in range(8):
        page = writer.add_blank_page(width=480,height=300)
        page[NameObject('/Resources')] = DictionaryObject({
            NameObject('/Font'):DictionaryObject({NameObject('/F1'):font})})
        stream = DecodedStreamObject()
        stream.set_data(f'BT /F1 12 Tf 30 150 Td ({label} {i+1}) Tj ET'.encode())
        page[NameObject('/Contents')] = writer._add_object(stream)
    writer.write(str(path))

with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    def run(*args,fail=False):
        p=subprocess.run([sys.executable,'-B',str(script/'context.py'),args[0],'demo',*args[1:]],env={**os.environ,'TEACH_COURSE_HOME':td,'PYTHONUTF8':'1'},capture_output=True,encoding='utf8')
        assert bool(p.returncode)==fail,(args,p.stderr)
        return p.stdout
    for f in ['W1.2_Regression_1.pdf','W1.3_Regression_2.pdf']:
        pdf(root/f, 'Regression is a test '+f)
    d=dict(title='测试',source=td,requires={'高等数学':'函数'},route=['导览','估价','验证'],done=[],weak=[],pending=[],resume='开课',map=[dict(ref='a',topic='回归（Regression）',chapter='估价'),dict(ref='b',topic='其他章节专用',chapter='验证')])
    (root/'course-demo.json').write_text(json.dumps(d))
    (root/'profile.json').write_text(json.dumps({'高等数学':'中'}))
    assert '新解析 2' in run('index')
    assert '复用 2' in run('index')
    assert '待人工核对' in run('turn')
    run('reviewed')
    run('save','--finish','0','--resume','回到原题','--weak','平方','--defer','推导','--case','房价')
    t=run('turn','--pdf','W1.2_Regression_1.pdf','--span','8')
    assert all(x in t for x in ['高等数学=中','薄弱 平方','推导','房价','回到原题','回归（Regression）','Regression is','中文译名']) and '其他章节专用' not in t
    run('save','--understood','平方','--resolved','推导','--cover','a · 回归（Regression）')
    t=run('turn')
    assert '薄弱 平方' not in t and '待回讲' not in t and '回归（Regression）' not in t
    assert '已讲 a' in run('turn','--all')
    notes=root/'薄弱知识点.md'
    assert '平方' in notes.read_text('utf8').split('## 已掌握归档')[1]
    with notes.open('a',encoding='utf8') as f: f.write('个人笔记勿删')
    run('save','--rate','误差抵消','2','需要提示')
    assert '★★☆☆☆' in run('turn')
    run('save','--rate','误差抵消','4','独立做对')
    assert '误差抵消' not in run('turn')
    run('save','--rate','误差抵消','3','换题后仍需要提示')
    assert '误差抵消（★★★☆☆' in run('turn')
    old=notes.read_text('utf8')
    assert all(x in old for x in ('个人笔记勿删','独立做对','换题后仍需要提示'))
    run('save','--rate','未暴露困难','5','仅讲过',fail=True)
    run('save','--rate','误差抵消','6','无效',fail=True)
    assert old==notes.read_text('utf8')
    run('save','--rate','误差抵消','5','能迁移')
    assert '误差抵消' not in run('turn')
    # Each call starts an independent process with no chat history.
    run('save','--last','调价后误差变小','--question','为何加十万元','--goal','找最佳调整量','--mode','derive')
    stable=run('turn')
    assert '为何加十万元' in stable and '先别急着求导' in stable
    run('save','--return-to','回到调整量')
    examples={k:(script.parent/'references'/('class-'+k+'.md')).read_text('utf8').strip() for k in ('concepts','math','dialogue')}
    for mode in ('answer','correct','concept','naming','method','formula','derive','bridge'):
        reply=run('turn','--mode',mode)
        assert '回到调整量' in reply and '找最佳调整量' in reply
        kind='dialogue' if mode in ('answer','correct') else 'math' if mode in ('naming','formula','derive') else 'concepts'
        assert examples[kind] in reply and '发出前默查' in reply.splitlines()[-1]
        assert reply.count('完整范课开始')==1
    run('save','--rejoin')
    for _ in range(12):
        assert run('turn')==stable
    run('save','--finish','1','--resume','换章','--last','已经估价','--goal','检验新数据','--mode','bridge')
    new=run('turn')
    assert '待回讲 为何加十万元' in new and '先别急着求导' not in new and '检验新数据' in new
    assert '其他章节专用' in new and '调价后误差变小' not in new
    run('save','--resolved','为何加十万元','--question','为何按平均值比较？')
    assert '为何加十万元' not in run('turn')
    run('save','--answered','--question','怎样选组数？','--goal','调整组数')
    latest=run('turn')
    assert '为何按平均值比较？' not in latest and '怎样选组数？' in latest
    run('save','--answered')
    assert '怎样选组数？' not in run('turn')
    run('turn','--mode','invalid',fail=True)
    pdf(root/'W1.2_Regression_1.pdf', 'Updated')
    assert '索引待更新' in run('turn')
    run('find','Regression',fail=True)
    assert '复用 1，新解析 1' in run('index')
    assert '待人工核对映射 1' in run('turn')
    print('PASS: cache, change detection, resume, selective retrieval, reminders, coverage and weak points')
