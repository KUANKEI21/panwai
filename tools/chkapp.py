#!/usr/bin/env python3
# 檢查應用課講課（content/app）：chkapp.py <id…>
import json,sys,re,os;sys.path.insert(0,__file__.rsplit('/',1)[0]);a=sys.argv[1:];sys.argv=['x'];import plain
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for i in a:
    e=[]
    try:
        d=json.load(open(f'{R}/content/app/{i}.json'));s=d['sections'];n=sum(len(p) for x in s for p in x['p'])
        if set(d)!={'sections'} or not 3<=len(s)<=5:e.append('只有 sections，3–5 節')
        if not 620<=n<=1050:e.append(f'正文 {n} 字，要 620–1050')
        for x in s:
            if len(x['h'])>26:e.append('小標題太長：'+x['h'])
            if any(len(p)>190 for p in x['p']):e.append('有段落超過 190 字：'+x['h'])
        for p,x in plain.leaves(d):
            for y in plain.sbad(x,p):e.append(p+' '+y)
    except Exception as x:e.append(repr(x)[:200])
    print(i,'通過' if not e else json.dumps(e,ensure_ascii=False))
