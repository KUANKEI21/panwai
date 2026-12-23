import sys,os,glob,threading,http.server,functools
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SITE=R+'/site';OUT=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=SITE));threading.Thread(target=srv.serve_forever,daemon=True).start();B='http://127.0.0.1:%d/'%srv.server_port
import json;D=json.load(open(R+'/tools/all.json'))
exe=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[0]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe);err=[]
    for n in(180,192,512):
        q=b.new_page(viewport={'width':n,'height':n});q.set_content('<body style="margin:0">'+open(SITE+'/icon.svg').read().replace('<svg','<svg width="%d" height="%d"'%(n,n),1));q.screenshot(path=SITE+'/icon-%d.png'%n);q.close()
    pg=b.new_page(viewport={'width':1200,'height':900});pg.on('pageerror',lambda e:err.append(str(e)[:200]))
    pg.goto(B);pg.wait_for_selector('.hero')
    go=lambda r:(pg.evaluate("h=>{location.hash=h}",r),pg.wait_for_timeout(60))
    rs=['today','course','brief','scen','lab','review','dict','me','exam/all','exam/0','lab/bond','lab/real','lab/vix','lab/option']+['lesson/'+l['id'] for l in D['lessons']]+['scen/%d'%i for i in range(len(D['scen']))]
    for w in(1200,390):
        pg.set_viewport_size({'width':w,'height':844})
        for r in rs:
            go(r)
            if r.startswith('lesson'):pg.click('#rv') if pg.is_visible('#rv') else 0
            if r.startswith('scen/'):pg.click('#pk button')
            if pg.evaluate('document.documentElement.scrollWidth-innerWidth')>1 or len(pg.inner_text('#app'))<(20 if r=='review' else 60):print('CHECK',w,r)
    go('lab/bond');print(pg.inner_text('#res')[:120]);go('lab/discount');print(pg.inner_text('#res')[:200]);go('lab/option');print(pg.inner_text('#res')[:60])
    go('lesson/discount');pg.click('#rv')
    for z in pg.query_selector_all('.qz'):z.query_selector('[data-k="1"]').click()
    print(pg.inner_text('.end'));pg.fill('#say','測試');pg.click('#ans');pg.click('#fin');pg.wait_for_timeout(100)
    print('done',pg.inner_text('.big'));go('review');print('card',pg.inner_text('.card b'));pg.click('#sh');pg.click('[data-r="1"]')
    go('exam/0');pg.query_selector('.qz').query_selector('[data-k="2"]').click();go('exam/wrong');print('wrong',len(pg.query_selector_all('.qz')))
    go('brief');pg.click('#ex');pg.wait_for_timeout(100);print('marks',len(pg.query_selector_all('mark')));pg.click('mark');print(pg.inner_text('#tip'))
    brief=os.path.expanduser('~/.hermes/cache/scratch/brief_20261223.md')
    if os.path.exists(brief):pg.fill('#tx',open(brief).read());pg.click('#go');print(pg.evaluate("[...new Set([...document.querySelectorAll('mark')].map(m=>m.textContent+'→'+m.dataset.t))].join(' ')"))
    go('today');pg.fill('#g0','a<b>');pg.click('#sv');pg.reload();pg.wait_for_selector('.hero');print('persist',pg.input_value('#g0'),pg.inner_text('.big'))
    with pg.expect_download() as d:go('me');pg.click('#ex')
    d.value.save_as(OUT+'/bk.json');pg.evaluate('localStorage.clear()');pg.reload();go('me');pg.set_input_files('#fi',OUT+'/bk.json');pg.wait_for_timeout(200);print('import',pg.inner_text('.now strong'))
    ids={l['id'] for l in D['lessons']}
    for r,w,dk in[('today',1200,0),('today',390,0),('lesson/sdshift',1200,0),('lesson/control',390,0),('scen/0',1200,0),('lab/option',1200,1),('brief',1200,0),('course',390,1)]:
        if r.startswith('lesson') and r[7:] not in ids:continue
        pg.emulate_media(color_scheme='dark' if dk else 'light');pg.set_viewport_size({'width':w,'height':900});go(r)
        if r=='brief':pg.click('#ex');pg.click('mark')
        if r.startswith('lesson') and pg.is_visible('#rv'):pg.click('#rv')
        if r=='scen/0':pg.click('#pk button')
        pg.wait_for_timeout(400);pg.screenshot(path=f"{OUT}/{r.replace('/','_')}_{w}.png",full_page=r!='course')
    print('errors',err);b.close()
