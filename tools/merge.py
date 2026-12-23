#!/usr/bin/env python3
# 把改好的草稿寫回 content/：merge.py <草稿資料夾>。教科課→core/*.json；應用課→a.txt、b.txt
import json,os,re,sys
D=sys.argv[1];sys.argv=['x'];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import plain
C=plain.C;n=0
for f in os.listdir(D):
    i=f[:-5];p=f'{C}core/{i}.json'
    if not f.endswith('.json') or i in plain.APPS:continue
    if os.path.exists(p):o=json.load(open(p));o.update({k:v for k,v in json.load(open(f'{D}/{f}')).items() if k in plain.KEYS});json.dump(o,open(p,'w'),ensure_ascii=False,indent=1);n+=1
for f in('a.txt','b.txt'):
    out=[];cur=None
    def emit(i,q,S):
        a=json.load(open(f'{D}/{i}.json')) if os.path.exists(f'{D}/{i}.json') else plain.APPS[i]['d'];L=['#L '+q]+['S '+x for x in S]+['N '+a['N']]+['E '+x for x in a['E']]+['C '+' > '.join(a['C'])]
        if a.get('M'):L.append('M '+'|'.join(a['M']))
        L+=['X '+a['X'],'B '+'||'.join(a['B']),'T '+'||'.join(a['T'])]+['Q '+'||'.join(x) for x in a['Q']];assert all('\n' not in x for x in L),i;return L+['']
    for l in open(C+f):
        if l.startswith('#U'):out+=[l.rstrip('\n')]
        elif l.startswith('#L '):q=l[3:].rstrip('\n');i=q.split('|')[0];out+=emit(i,q,plain.APPS[i]['S']);n+=1
    open(C+f,'w').write('\n'.join(out)+'\n')
print('合併',n,'堂')
