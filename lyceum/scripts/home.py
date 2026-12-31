"""Local, per-OS-user course home. Python 3.10+, standard library only."""
import argparse, json, os, re, secrets, subprocess, sys, tempfile, time, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

ROOT = Path(os.environ.get('TEACH_COURSE_HOME', Path.home()/'.teach-course')).resolve()
ROOT.mkdir(parents=True, exist_ok=True)
PROFILE = ROOT/'profile.json'
LEVELS = ['未选择','没学过','学过但忘了','低','中','高']
def read(p, fallback=None):
    return json.loads(p.read_text('utf-8-sig')) if p.exists() else fallback

def save(p, data):
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=p.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    os.replace(f.name,p)

def file(key):
    if not re.fullmatch('[a-z0-9][a-z0-9_-]{0,60}',key):
        raise ValueError('invalid course ID')
    return ROOT/('course-'+key+'.json')

def courses():
    return {p.stem[7:]:read(p)['title'] for p in sorted(ROOT.glob('course-*.json'))}

def state(key):
    d=read(file(key))
    if not d: raise ValueError('unknown course')
    profile=read(PROFILE,{})
    return dict(d,course_id=key,levels={k:profile.get(k,'未选择') for k in d['requires']},choices=LEVELS,courses=courses())

def validate(d):
    def strings(xs):
        return isinstance(xs,list) and all(isinstance(i,str) and i.strip() for i in xs)
    if not (isinstance(d,dict) and isinstance(d.get('title'),str) and d['title'].strip()
            and isinstance(d.get('requires'),dict) and strings(list(d['requires'].values()))
            and strings(d.get('route')) and d['route'] and len(set(d['route']))==len(d['route'])
            and isinstance(d.get('mastery',{}),dict) and set(d.get('mastery',{}))<=set(d['route'])
            and strings(list(d.get('mastery',{}).values()))
            and all(strings(d.get(k,[])) for k in ['done','weak','pending','covered'])
            and set(d.get('done',[]))<=set(d['route']) and isinstance(d.get('resume',''),str)):
        raise ValueError('check course schema, unique route and progress keys')

def serve(key,ready):
    token='/'+secrets.token_urlsafe(22)+'/'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def reply(self,data,kind='application/json'):
            b=data if isinstance(data,bytes) else json.dumps(data,ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header('Content-Type',kind+'; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'")
            self.send_header('Content-Length',str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        def handle_page(self,post):
            if self.headers.get('Host')!=host or not self.path.startswith(token):
                return self.send_error(403)
            path=urlsplit(self.path).path[len(token):]
            if not post and not path:
                return self.reply(Path(__file__).with_name('home.html').read_bytes(),'text/html')
            if not path.startswith('data/'): return self.send_error(404)
            current=path[5:] or key
            try:
                data=state(current)
                if post:
                    if self.headers.get('Origin')!='http://'+host or self.headers.get('Content-Type')!='application/json':
                        return self.send_error(403)
                    n=int(self.headers.get('Content-Length','0'))
                    if not 0<n<65536: return self.send_error(413)
                    patch=json.loads(self.rfile.read(n))
                    if not isinstance(patch,dict) or any(k not in data['requires'] or v not in LEVELS for k,v in patch.items()):
                        return self.send_error(400)
                    save(PROFILE,{**read(PROFILE,{}),**patch})
                    data=state(current)
                self.server.used=time.monotonic()
                self.reply(data)
            except (ValueError,TypeError): self.send_error(400)
        def do_GET(self): self.handle_page(False)
        def do_POST(self): self.handle_page(True)
    with HTTPServer(('127.0.0.1',0),Handler) as s:
        host='127.0.0.1:'+str(s.server_port)
        s.timeout=5
        s.used=time.monotonic()
        save(ready,'http://'+host+token)
        while time.monotonic()-s.used<7200: s.handle_request()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['list','put','show','open','serve'])
    parser.add_argument('id',nargs='?')
    parser.add_argument('input',nargs='?',type=Path)
    parser.add_argument('--link',action='store_true')
    a=parser.parse_args()
    if a.action=='list': return courses()
    path=file(a.id)
    if a.action=='put':
        delta=read(a.input)
        if not isinstance(delta,dict) or set(delta)&{'levels','choices','courses','course_id'}:
            raise ValueError('supply course fields only')
        data={'done':[],'weak':[],'mastery':{},'covered':[],'pending':[],'resume':'第 0 章',**read(path,{}),**delta}
        validate(data)
        save(path,data)
        import weakness
        weakness.sync(a.id,data)
        return str(path)
    if a.action=='show': return state(a.id)
    if a.action=='serve': return serve(a.id,a.input)
    state(a.id)
    ready=ROOT/('ready-'+secrets.token_hex(12)+'.json')
    opts={'creationflags':0x208} if os.name=='nt' else {'start_new_session':True}
    subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'serve',a.id,str(ready)],
        stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**opts)
    for _ in range(100):
        if ready.exists():
            url=read(ready)
            ready.unlink()
            if not a.link: webbrowser.open(url)
            return url
        time.sleep(.05)
    raise RuntimeError('local server did not start')

if __name__=='__main__':
    if sys.stdout: sys.stdout.reconfigure(encoding='utf-8')
    out=main()
    if out is not None: print(out if isinstance(out,str) else json.dumps(out,ensure_ascii=False,indent=2))
