#!/usr/bin/env python3
"""把 Hermes 每日簡報放上網站。
brief.py            讀最新一份，內容有變才經 GitHub API 更新 site/brief.json（Hermes cron 用；正常時沒有輸出）
brief.py <md> <out> 只轉換成檔案
"""
import base64,datetime,glob,json,os,re,subprocess,sys
SRC=os.path.expanduser('~/.hermes/cron/output/a4dea8319f29');API='repos/KUANKEI21/panwai/contents/site/brief.json'
def parse(path):
    t=open(path,encoding='utf8').read();i=t.rfind('\n## Response')
    if i<0:return None
    secs=[];cur=['',[]]
    for l in t[i+12:].strip().split('\n'):
        if re.match(r'^\W*每日簡報',l):l='*每日簡報*'
        m=re.match(r'^\*([^*]+)\*(.*)$',l.strip())
        if m:secs.append(cur);cur=[m[1].strip(),[m[2].strip()] if m[2].strip() else []]
        else:cur[1].append(l.strip(' \u3000'))
    secs.append(cur);secs=[(h,'\n'.join(b).strip()) for h,b in secs]
    k=next((i for i,(h,_) in enumerate(secs) if '每日簡報' in h),None)
    if k is None:return None
    s=re.sub(r'^(一句)?總覽：','',secs[k][1]).split('\n')[0];keep=[(h,b) for h,b in secs[k+1:] if b]
    if len(keep)<2 or not s:return None
    return{'date':os.path.basename(path)[:10],'sum':s,'secs':[{'h':h,'b':b} for h,b in keep if not h.startswith('今日概念')],'concept':next((b for h,b in keep if h.startswith('今日概念')),None)}
def gh(*a,data=None):
    return subprocess.run(['/opt/homebrew/bin/gh','api',*a],input=data,capture_output=True,text=True,timeout=60)
def main():
    today=os.environ.get('BRIEF_DATE') or datetime.date.today().isoformat();fs=sorted(glob.glob(f'{SRC}/{today}_*.md'))
    r=next((x for x in map(parse,reversed(fs)) if x),None)
    if not r:return            # 今天還沒有可用的簡報，網站保留上一份
    new=json.dumps(r,ensure_ascii=False,indent=1);g=gh(API)
    if g.returncode and '404' not in g.stderr:sys.exit('行情源碼簡報：讀不到 GitHub\n'+g.stderr[:300])
    body={'message':f'Daily brief {today}','content':base64.b64encode(new.encode()).decode(),'branch':'main'}
    if not g.returncode:
        o=json.loads(g.stdout);body['sha']=o['sha']
        if base64.b64decode(o['content']).decode()==new:return
    me=subprocess.run(['git','-C',os.path.expanduser('~/Documents/claude-out/html/panwai'),'config','user.email'],capture_output=True,text=True).stdout.strip()
    if not me.endswith('@users.noreply.github.com'):sys.exit('行情源碼簡報：找不到 noreply 電郵，沒有上傳')
    body['committer']=body['author']={'name':'KUANKEI21','email':me}
    p=gh('-X','PUT',API,'--input','-',data=json.dumps(body))
    if p.returncode:sys.exit('行情源碼簡報：上傳失敗\n'+p.stderr[:300])
if __name__=='__main__':
    if len(sys.argv)==3:
        r=parse(sys.argv[1])
        if not r:sys.exit('格式不符')
        open(sys.argv[2],'w').write(json.dumps(r,ensure_ascii=False,indent=1))
    else:main()
