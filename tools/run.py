#!/usr/bin/env python3
# 通順化全程：run.py <草稿資料夾>。按課程次序，每堂：改寫（plain）→ 學生讀者挑錯並修（reader）。可中斷重跑；免費MiniMax 用到 97% 就只用混元。
import json,os,subprocess,sys,threading,time
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1];os.environ.update(DRAFT=D,FIX='1');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.argv=['x',D,'-'];import plain,reader
CAP={'minimax-code':97};MG='/Applications/magpie.app/Contents/MacOS/magpie'
def quota():
    try:
        for p in json.loads(subprocess.run([MG,'quota','--json'],capture_output=True,text=True,timeout=60).stdout):
            c=CAP.get(p['provider']);w=p.get('windows') or []
            if c and w:(plain.OFF.add if w[0]['used']>=c else plain.OFF.discard)(p['provider']);print(time.strftime('%H:%M'),p['provider'],w[0]['used'],flush=True)
    except Exception as e:print('quota',repr(e)[:80],flush=True)
def loop():
    while 1:time.sleep(120);quota()
def job(i):
    f=f'{D}/{i}.json';k=f'{D}/done/{i}'
    while not os.path.exists(k):
        try:
            if not os.path.exists(f):print(*plain.one(i)[:2],flush=True)
            if not os.path.exists(f):job.n[i]=job.n.get(i,0)+1
            else:
                _,a,b=reader.one(i);open(k,'w').write(json.dumps([a,b],ensure_ascii=False));print('完成',i,len(a),b,flush=True)
            if job.n.get(i,0)>2:return print('!! 放棄',i,flush=True)
        except Exception as e:print('再試',i,repr(e)[:80],flush=True);time.sleep(45)
job.n={}
if __name__=='__main__':
    os.makedirs(D+'/done',exist_ok=True);order=[i for p in json.load(open(plain.R+'/tools/all.json'))['parts'] for i in p['l']];quota();threading.Thread(target=loop,daemon=True).start()
    with ThreadPoolExecutor(3) as ex:list(ex.map(job,order))
    print('全部完成',len(os.listdir(D+'/done')),'堂',flush=True)
