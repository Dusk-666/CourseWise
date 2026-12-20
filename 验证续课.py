from pathlib import Path
import os, tempfile, subprocess, sys, json

base=Path(__file__).resolve().parent
script=Path(sys.argv[1]) if len(sys.argv)>1 else base/'teach-course'/'scripts'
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
    # Each call starts an independent process with no chat history.
    run('save','--last','调价后误差变小','--question','为何加十万元','--goal','找最佳调整量','--mode','derive')
    stable=run('turn')
    assert '为何加十万元' in stable and '先别急着求导' in stable
    run('save','--return-to','回到调整量')
    samples=set()
    for mode in ('answer','correct','concept','naming','method','formula','derive','bridge'):
        reply=run('turn','--mode',mode)
        assert '回到调整量' in reply and '找最佳调整量' in reply
        assert reply.count('语气示范')==1 and '发出前默查' in reply.splitlines()[-1]
        samples.add(reply.split('语气示范')[1].split('测试 第')[0])
    assert len(samples)==8
    run('save','--rejoin')
    for _ in range(12):
        assert run('turn')==stable
    run('save','--finish','1','--resume','换章','--last','已经估价','--goal','检验新数据','--mode','bridge')
    new=run('turn')
    assert '为何加十万元' not in new and '先别急着求导' not in new and '检验新数据' in new
    assert '其他章节专用' in new and '调价后误差变小' not in new
    run('turn','--mode','invalid',fail=True)
    pdf(root/'W1.2_Regression_1.pdf', 'Updated')
    assert '索引待更新' in run('turn')
    run('find','Regression',fail=True)
    assert '复用 1，新解析 1' in run('index')
    assert '待人工核对映射 1' in run('turn')
    print('PASS: cache, change detection, resume, selective retrieval, reminders, coverage and weak points')
