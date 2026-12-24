# figtest.py <輸出資料夾> <寬> <第幾份/共幾份>：逐堂畫圖，查字疊字、出界、空圖，並存總覽圖。可同時跑，例：1200 0/2、1200 1/2、375 0/2、375 1/2
import sys,os,glob,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT,W=sys.argv[1],int(sys.argv[2]);PI,PN=map(int,sys.argv[3].split('/'));os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=R+'/site'));threading.Thread(target=srv.serve_forever,daemon=True).start();B='http://127.0.0.1:%d/'%srv.server_port
L=[l for l in json.load(open(R+'/tools/all.json'))['lessons'] if l['p']%PN==PI];exe=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[0]
JS='''()=>{const o=[];document.querySelectorAll('.fg').forEach(f=>{const n=f.querySelector('h3').textContent,b=f.getBoundingClientRect();if(b.height<120)o.push(n+' 太矮');if(f.scrollWidth>f.clientWidth+1)o.push(n+' 橫向出界');
f.querySelectorAll('svg').forEach(s=>{const v=s.viewBox.baseVal,t=[...s.querySelectorAll('text')].filter(x=>x.textContent).map(x=>[x.textContent,x.getBBox()]);t.forEach(([a,p],i)=>{if(p.x<-1||p.x+p.width>v.width+1||p.y<-1||p.y+p.height>v.height+1)o.push(n+' 出界：'+a);t.slice(i+1).forEach(([c,q])=>{const w=Math.min(p.x+p.width,q.x+q.width)-Math.max(p.x,q.x),h=Math.min(p.y+p.height,q.y+q.height)-Math.max(p.y,q.y);if(w>2&&h>3)o.push(n+' 相疊：'+a+' / '+c)})})});
f.querySelectorAll('.fsc>div').forEach(d=>{if(d.scrollHeight>d.clientHeight+2)o.push(n+' 疊塊字滿：'+d.textContent)})});return o}'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe);err=[];bad=n=0
    for w,dk in[(W,W<999)]:
        pg=b.new_page(viewport={'width':w,'height':900},color_scheme='dark' if dk else 'light');pg.on('pageerror',lambda e:err.append(str(e)[:200]));pg.goto(B);pg.wait_for_selector('.fr h1')
        for l in L:
            pg.evaluate("h=>{location.hash=h}",'lesson/%s/1'%l['id']);pg.wait_for_timeout(25);k=pg.locator('.fg').count();n+=k
            if k!=len(l['F']):print('!! 圖數不對',l['id'],k,len(l['F']))
            if pg.evaluate('document.documentElement.scrollWidth-innerWidth')>1:print('!! 頁面橫向出界',w,l['id'])
            for x in pg.evaluate(JS):bad+=1;print(w,l['id'],x)
        # 總覽：每部一張
        for u in sorted({l['p'] for l in L}):
            h=[]
            for l in L:
                if l['p']==u:
                    pg.evaluate("h=>{location.hash=h}",'lesson/%s/1'%l['id']);pg.wait_for_timeout(15);h+=pg.evaluate("i=>[...document.querySelectorAll('.fg')].map(f=>f.outerHTML.replace('<h3>','<h3>'+i+'｜'))",l['id'])
            for z in range(0,len(h),16 if w>999 else 12):
                pg.evaluate("([h,w])=>{document.querySelector('#app').innerHTML='<div id=ov class=lesson style=\"display:grid;gap:10px;align-items:start;width:'+w+'px;padding:10px;background:var(--bg);grid-template-columns:repeat('+Math.round(w/(w>1300?400:340))+',minmax(0,1fr))\">'+h.join('')+'</div>'}",[h[z:z+(16 if w>999 else 12)],1600 if w>999 else 1360]);pg.locator('#ov').screenshot(path='%s/%d_%d_%02d.png'%(OUT,w,u,z))
        pg.close()
    print('圖',n,'問題',bad,'錯誤',sorted(set(err)));b.close()
