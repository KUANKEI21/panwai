#!/usr/bin/env python3
# 用另一個模型（Hermes DeepSeek）盲做題目＋查事實。用法：review.py quiz|fact
import json,os,random,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.abspath(__file__));D=json.load(open(R+'/all.json'));random.seed(7)
def ask(p):
    r=subprocess.run(['hermes','--ignore-rules','-t','','-z',p],capture_output=True,text=True,timeout=500);return r.stdout.strip() or 'ERR '+r.stderr[-300:]
if sys.argv[1]=='quiz':
    qs=[]
    for l in D['lessons']:
        for i,q in enumerate(l['Q']):
            o=q[1:4];random.shuffle(o);qs.append((l['id']+'/'+str(i),q[0],o,o.index(q[1])))
    def run(c):
        t='\n'.join(f"{i+1}. {q[1]}\n"+'\n'.join(f"  {'ABC'[j]}. {x}" for j,x in enumerate(q[2])) for i,q in enumerate(c))
        a=ask('你是經濟學教授。逐題作答。每題一行，格式「題號 答案字母」；若多於一個選項合理、題目有誤或有歧義，在同一行後面加「# 原因」。只輸出答案行。\n\n'+t)
        out=[]
        for m in re.finditer(r'^\s*(\d+)[.、:： ]+\s*([ABC])(.*)$',a,re.M):
            q=c[int(m[1])-1]
            if 'ABC'.index(m[2])!=q[3] or '#' in m[3]:out.append((q[0],q[1],q[2],'正解',q[2][q[3]],'它答',m[2]+m[3]))
        return len(re.findall(r'^\s*\d+[.、:： ]+\s*[ABC]',a,re.M)),out
    cs=[qs[i:i+28] for i in range(0,len(qs),28)]
else:
    def run(c):
        t=json.dumps([{k:l[k] for k in('id','S','N','E','C','M','X','B','T')} for l in c],ensure_ascii=False)
        return 1,[ask('你是嚴格的金融學審稿人。以下是給交易者的經濟課文（JSON：S 寓言 N 定義 E 解釋 C 因果鏈 M 對納指/黃金/比特幣 X 例外 B 新聞解讀 T 問答）。只找「事實錯、數字錯、因果方向錯、寓言機制和所教概念不一致」。文風和可補充的內容不要提。2026 年的數據視為已核實。每項一行：id｜原句｜錯在哪｜正確寫法。沒有就寫「無」。\n\n'+t)]
    cs=[D['lessons'][i:i+8] for i in range(0,len(D['lessons']),8)]
with ThreadPoolExecutor(5) as x:
    n=0
    for k,o in x.map(run,cs):
        n+=k
        for y in o:print(y)
    print('回覆',n)
