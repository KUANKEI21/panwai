# 老用戶更新測試：先用上一個 commit 的版本打開，再換成現在的 site，看是否換上新版
import subprocess,os,glob,threading,http.server,functools,tempfile
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));T=tempfile.mkdtemp();OLD,NEW=T+'/old',T+'/new';os.makedirs(OLD)
subprocess.run(f"git -C '{R}' archive {os.environ.get('OLD','HEAD')} site | tar x -C '{OLD}'",shell=True,check=True)
import shutil;shutil.copytree(R+'/site',NEW+'/site');cur=[OLD]
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p):s.directory=cur[0]+'/site';return super().translate_path(p)
    def end_headers(s):s.send_header('Cache-Control','max-age=600');super().end_headers()
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();B='http://localhost:%d/'%srv.server_port
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[0]);g=b.new_context().new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:150]))
    g.goto(B);g.wait_for_selector('#app h1,#app h2');g.evaluate("localStorage.panwai=JSON.stringify({done:{scarcity:'2026-12-23'},cards:{},wrong:{},say:{},log:{},talk:{},exam:{},step:{}})");g.evaluate("navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.ready)");g.wait_for_timeout(1200);g.reload();g.wait_for_timeout(600);print('舊版',g.locator('.fr').count())
    cur[0]=NEW
    for i in range(2):
        g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())");g.wait_for_timeout(2000);g.reload();g.wait_for_timeout(900);print('換版後第',i+1,'次打開',g.locator('.fr').count(),g.locator('.fr-w').inner_text() if g.locator('.fr').count() else '')
    f=NEW+'/site/sw.js';t=open(f).read();open(f,'w').write(t.replace("const V='p-","const V='p-x"));f=NEW+'/site/app.js';t=open(f).read();open(f,'w').write(t.replace('打開這間房','打開這間新房'))
    g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())");g.wait_for_timeout(3000);print('再出新版，沒按重新整理：','打開這間新房' in g.inner_text('#app'),'錯誤',er);b.close()
