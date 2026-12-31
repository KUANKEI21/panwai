#!/usr/bin/env python3
"""新 app 總檢查。check.py [資料夾]：每頁開一次（手機、深色、電腦），查錯誤、闊度、連結、出處、講法有沒有留住。check.py live：逐個檔案和線上比對。"""
import functools,glob,http.server,json,os,re,sys,threading,urllib.request
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[1] if len(sys.argv)>1 else ''
S=A if A and A!='live' else R+'/site'
if A=='live':
    bad=[]
    for f in sorted(os.listdir(S)):
        if f=='brief.json' or f.startswith('.'):continue
        try:x=urllib.request.urlopen(f'https://kuankei21.github.io/panwai/{f}?t={os.getpid()}',timeout=30).read()
        except Exception as e:x=repr(e).encode()
        if x!=open(S+'/'+f,'rb').read():bad.append(f)
    print('線上和本機不同：'+'、'.join(bad) if bad else '線上和本機一樣');sys.exit(bool(bad))
from playwright.sync_api import sync_playwright as P
T=''.join(open(f'{S}/{f}.js').read() for f in('book1','book2','case','say'));bad=[]
ids=re.findall(r"^\{id:'(\w+)',q:'",T,re.M);keys=set(re.findall(r"^(\w+):\[|,(\w+):\['",open(S+'/src.js').read(),re.M));keys={a or b for a,b in keys}
for a in re.findall(r"\b(?:s|src):\[((?:'\w+',?)+)\]",T):
    for k in re.findall(r'\w+',a):
        if k not in keys:bad.append('沒有這個出處 '+k)
for k in re.findall(r"to:'(\w+)'",T)+[p['lesson'] for p in json.load(open(S+'/story.json'))['posts']]:
    if k not in ids:bad.append('沒有這一課 '+k)
if len(ids)!=36 or len(set(ids))!=36:bad.append(f'課數 {len(ids)}')
for w in re.findall(r'[嘅咗唔係喺嚟啲冇佢哋睇咁嘢乜]|——|—|[这为们会经济价钱]',T):
    if w in '嘅咗唔喺嚟啲冇佢哋睇咁嘢乜——这为们会经济价钱' and w not in '會':bad.append('用字 '+w)
if bad:print('\n'.join(dict.fromkeys(bad)));sys.exit(1)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=S));threading.Thread(target=sv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{sv.server_port}/';os.makedirs(R+'/shots',exist_ok=True)
pages=['today','course','say','dict','brief','case/land','case/y26']+['lesson/'+i for i in ids];shot={'today','course','say','case/y26','case/land','lesson/loan','lesson/real','lesson/gold','lesson/opt','lesson/clock','lesson/fut','lesson/bond'}
with P() as p:
    b=p.chromium.launch(executable_path=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[-1])
    for n,w,c in(('phone',390,'light'),('dark',390,'dark'),('desktop',1200,'light')):
        g=b.new_page(viewport=dict(width=w,height=844),color_scheme=c,service_workers='block');e=[];g.on('pageerror',lambda x:e.append(str(x)));g.goto(U);g.wait_for_selector('h1')
        for q in pages:
            g.evaluate("h=>{location.hash=h}",q);g.wait_for_timeout(60);h=g.inner_text('h1');t=g.inner_text('#app')
            if len(t)<150 or 'undefined' in t or 'NaN' in g.content():bad.append(f'{n} {q} 內容不對')
            if g.evaluate('document.documentElement.scrollWidth')>w:bad.append(f'{n} {q} 太闊')
            for a in g.eval_on_selector_all('#app a[href^="#"]','a=>a.map(x=>x.getAttribute("href").slice(1))'):
                if a not in pages and not re.match(r'today/|p\d$',a):bad.append(f'{q} 連結壞了 {a}')
            if q in shot and (n!='dark' or q in('course','lesson/real','case/y26')):
                g.evaluate("document.querySelector('header').style.position='static';document.querySelector('#nav').style.position='static'");g.wait_for_timeout(500);g.screenshot(path=f'{R}/shots/{n}-{q.replace("/","-")}.png',full_page=True)
        g.evaluate("location.hash='lesson/loan'");g.wait_for_selector('[data-say]');g.fill('[data-say]','試');g.click('.op button');assert_=g.inner_text('.vd');g.reload();g.wait_for_selector('[data-say]')
        if g.input_value('[data-say]')!='試' or len(assert_)<10:bad.append(n+' 講法或判斷沒有用')
        g.click('[data-nx]');g.wait_for_timeout(80)
        if '物價一定升' not in g.inner_text('h1'):bad.append('下一課不通')
        bad+=[n+' '+x for x in e]
    b.close()
print('\n'.join(dict.fromkeys(bad)) or f'全部通過：{len(pages)} 頁 × 3');sys.exit(bool(bad))
