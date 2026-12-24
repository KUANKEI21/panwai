# test.py <輸出資料夾> pages|flow|sync|shots （可同時跑）
import sys,os,glob,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SITE=R+'/site';OUT,MODE=sys.argv[1:3];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=SITE));threading.Thread(target=srv.serve_forever,daemon=True).start();B='http://127.0.0.1:%d/'%srv.server_port
D=json.load(open(R+'/tools/all.json'));exe=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[0]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe);err=[]
    def page(ctx=None,w=1200,h=860):
        pg=(ctx or b).new_page(viewport={'width':w,'height':h}) if not ctx else ctx.new_page();pg.on('pageerror',lambda e:err.append(str(e)[:200]));pg.goto(B);pg.wait_for_selector('.fr h1');return pg
    go=lambda pg,r,t=50:(pg.evaluate("h=>{location.hash=h}",r),pg.wait_for_timeout(t))
    if MODE=='pages':
        pg=page();rs=['today','course','tools','brief','scen','review','dict','me','exam/all','exam/wrong']+['exam/%d'%i for i in range(len(D['parts']))]+['course/%d'%i for i in range(len(D['parts']))]+['lab/'+x for x in'discount bond real vix option'.split()]+['scen/%d'%i for i in range(len(D['scen']))]+[f"lesson/{l['id']}/{k}" for l in D['lessons'] for k in range(7 if l.get('k') else 6)]
        for w in(1200,375):
            pg.set_viewport_size({'width':w,'height':812})
            for r in rs:
                go(pg,r,12)
                if pg.evaluate('document.documentElement.scrollWidth-innerWidth')>1 or len(pg.inner_text('#app'))<25:print('CHECK',w,r)
        print('頁',len(rs))
    if MODE=='flow':
        for n in(180,192,512):
            q=b.new_page(viewport={'width':n,'height':n});q.set_content('<body style="margin:0">'+open(SITE+'/icon.svg').read().replace('<svg','<svg width="%d" height="%d"'%(n,n),1));q.screenshot(path=SITE+'/icon-%d.png'%n);q.close()
        pg=page();pg.evaluate("localStorage.panwai=JSON.stringify({done:{supply:'2026-12-23'},cards:{},wrong:{'supply/0':1},say:{},log:{'2026-12-23':['舊','','']},exam:{},pace:3,brief:''})");pg.reload();pg.wait_for_selector('.fr h1');print('舊進度',pg.inner_text('.fr-w'))
        pg.click('.fr .btn');pg.wait_for_selector('.fable');pg.click('#gs [data-g="2"]');print('懸念',pg.inner_text('#gs .fb')[:12])
        for _ in range(4):pg.click('.bar .pri');pg.wait_for_timeout(40)
        print('步',pg.inner_text('.steps [aria-current]'));go(pg,'today');print('接續',pg.inner_text('.fr .btn'));go(pg,'lesson/scarcity/1');pg.click('[data-m="1"]');[pg.click(f'[data-m="{i}"]') for i in range(3)];print('口訣',pg.inner_text('.kj p').replace('\n',''));go(pg,'lesson/scarcity/5')
        for i,z in enumerate(pg.query_selector_all('.qz')):z.query_selector(f'[data-k="{2 if i==0 else 1}"]').click()
        print(pg.inner_text('.end').replace('\n',' '));pg.click('.bar .pri');pg.fill('#say','測試<b>');pg.click('#ans');pg.click('#fin');pg.wait_for_timeout(80);print(pg.inner_text('.done1 p').replace('\n',' '),pg.inner_text('.done1 .kjl').replace('\n',''));go(pg,'today');print(pg.inner_text('.fr-w'))
        go(pg,'exam/wrong');print('錯題',len(pg.query_selector_all('.qz')));go(pg,'review');print('故事卡',pg.locator('.stc').count());pg.click('#hn');pg.click('#sh');pg.click('[data-r="1"]');print('卡鍵',pg.evaluate("Object.keys(JSON.parse(localStorage.panwai).cards)"));pg.reload();pg.wait_for_selector('.card');print('重開保留',pg.evaluate("Object.keys(JSON.parse(localStorage.panwai).cards).length"))
        go(pg,'lesson/sdshift/2');pg.evaluate("()=>{const i=document.querySelector('[data-i=d]');i.value=20;i.dispatchEvent(new Event('input',{bubbles:true}))}");print('圖',pg.inner_text('#sdv .res'))
        go(pg,'me');print('舊三句',  '以前寫過的三句話' in pg.inner_text('#app'));go(pg,'brief');pg.click('details.ans summary');pg.click('#ex');pg.click('mark');print('簡報',len(pg.query_selector_all('mark')),pg.inner_text('#tip b'));pg.click('#go')
        pg.reload();print('重開後',pg.evaluate("Object.keys(JSON.parse(localStorage.panwai).done).length"))
    if MODE=='sync':
        G={};n=[0]
        def api(rt):
            q=rt.request;u=q.url.split('api.github.com')[1];m=q.method
            if q.headers.get('authorization')=='Bearer bad':return rt.fulfill(status=401,json={})
            if u.startswith('/gists?'):return rt.fulfill(json=[{'id':i,'created_at':g['c'],'files':{k:{} for k in g['f']}} for i,g in G.items()])
            if m=='POST':n[0]+=1;i='g%d'%n[0];G[i]={'c':str(n[0]),'f':{k:v['content'] for k,v in q.post_data_json['files'].items()}}
            else:i=u.split('/')[-1]
            if i not in G:return rt.fulfill(status=404,json={})
            if m=='PATCH':G[i]['f'].update({k:v['content'] for k,v in q.post_data_json['files'].items()})
            rt.fulfill(json={'id':i,'files':{k:{'content':v} for k,v in G[i]['f'].items()}})
        cs=[b.new_context(),b.new_context()];[c.route('https://api.github.com/**',api) for c in cs];A,Z=page(cs[0]),page(cs[1])
        st=lambda q:q.evaluate("JSON.parse(localStorage.panwai||'{}')")
        A.evaluate("localStorage.setItem('nihongo-gist',JSON.stringify({token:'tok',id:'x'}))")
        go(A,'lesson/scarcity/6');A.click('#fin');go(A,'today');A.click('.pick [data-a="1"]');go(A,'exam/0');A.query_selector('.qz [data-k="2"]').click()
        go(A,'me');A.click('#gn');A.wait_for_selector('#sy');print('A',A.inner_text('.okc'))
        go(Z,'lesson/sd/6');Z.click('#fin');go(Z,'me');Z.fill('#tk','bad');Z.click('#gc');Z.wait_for_timeout(200);print('壞權杖',Z.inner_text('#toast'),Z.evaluate("localStorage.getItem('panwai-gist')"))
        Z.fill('#tk','tok');Z.click('#gc');Z.wait_for_selector('#sy');s=st(Z);print('Z 有',sorted(s['done']),s['talk'],len(s['wrong']))
        w=list(s['wrong'])[0];go(Z,'exam/wrong');Z.query_selector('.qz [data-k="1"]').click();go(Z,'today');Z.click('#nxt');Z.click('.pick [data-a="0"]');go(Z,'me');Z.click('#sy');Z.wait_for_timeout(200)
        A.click('#sy');A.wait_for_timeout(200);s=st(A);print('A 有',sorted(s['done']),s['talk'],'錯題',s['wrong']);assert s['wrong']=={} and len(s['talk'])==2 and len(s['done'])==2
        raw=str(G);print('雲端明文外洩',any(x in raw for x in('talk','scarcity','tok')),'檔案數',len(G))
        # 兩邊不停互推？
        c=[0];cs[0].on('request',lambda r:c.__setitem__(0,c[0]+(r.method=='PATCH')));A.click('#sy');A.wait_for_timeout(200);A.click('#sy');A.wait_for_timeout(200);print('無改動時上傳次數',c[0])
    if MODE=='shots':
        for r,w,dk in[x.split('@') for x in sys.argv[3:]]:
            pg=page(w=int(w));pg.emulate_media(color_scheme='dark' if dk=='d' else 'light')
            pg.evaluate(f'window.__n={os.environ.get("N","3")}');pg.evaluate("n=>{const ids=n.slice(0,window.__n||3);localStorage.panwai=JSON.stringify({done:Object.fromEntries(ids.map(i=>[i,new Date().toLocaleDateString('sv')])),step:{sdshift:1}})}",[l['id'] for l in D['lessons']]);pg.reload();go(pg,r,900)
            if r=='brief':pg.click('mark')
            pg.screenshot(path=f"{OUT}/{r.replace('/','_')}_{w}{dk}.png");pg.close()
    print(MODE,'errors',sorted(set(err)));b.close()
