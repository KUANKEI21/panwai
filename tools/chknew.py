#!/usr/bin/env python3
# 檢查新寫的教案：chknew.py <資料夾> <id…>
import json,sys;sys.path.insert(0,__file__.rsplit('/',1)[0]);a=sys.argv[1:];sys.argv=['x'];import plain
K=set(plain.KEYS)|{'refs'}
for i in a[1:]:
    e=[]
    try:
        d={k:v for k,v in json.load(open(f'{a[0]}/{i}.json')).items() if k not in('q','fable','point')};m=K-set(d)
        if m or set(d)-K:e.append(f'欄位不符：缺 {m} 多 {set(d)-K}')
        else:
            n=sum(len(p) for s in d['sections'] for p in s['p'])
            if not 4<=len(d['sections'])<=6 or any(set(s)!={'h','p'} or not isinstance(s['p'],list) for s in d['sections']):e.append('sections 要 4–6 節，每節 {h,p:[段落]}')
            if n<1100:e.append(f'講課正文 {n} 字，要 1,200 以上')
            if len(d['goals'])!=3 or len(d['summary'])!=4:e.append('goals 3 項、summary 4 項')
            if set(d['example'])!={'q','steps','a'}:e.append('example 要有 q、steps、a')
            if not 4<=len(d['terms'])<=7 or any(len(t)!=3 for t in d['terms']):e.append('terms 4–7 項 [中文,英文,解釋]')
            if len(d['practice'])!=3 or any(len(t)!=2 for t in d['practice']):e.append('practice 3 組 [題,答]')
            if len(d['quiz'])!=6 or any(len(q)!=5 or len(set(q[1:4]))<3 for q in d['quiz']):e.append('quiz 6 題 [題,對,錯,錯,解]')
            for q in d['quiz']:
                L=[len(x) for x in q[1:4]]
                if L[0]>1.6*max(L[1:])+2:e.append('正確選項明顯較長，會洩露答案：'+q[0][:20])
            if not isinstance(d['refs'],list) or any(len(r)!=2 or not r[1].startswith('http') for r in d['refs']):e.append('refs [[名稱,網址]]')
            for p,x in plain.leaves({k:v for k,v in d.items() if k!='refs'}):
                for y in plain.sbad(x,p):e.append(p+' '+y)
    except Exception as x:e.append(repr(x)[:200])
    print(i,'通過' if not e else json.dumps(e,ensure_ascii=False))
