#!/usr/bin/env python3
# content/*.txt -> site/data.js；格式錯就停
import json,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C=R+'/content/'
units=[];L=[];cur=None
for f in('a.txt','b.txt'):
    for n,l in enumerate(open(C+f),1):
        l=l.rstrip('\n')
        if not l.strip():continue
        k,_,v=l.partition(' ');at=f'{f}:{n}'
        if k=='#U':t,d=v.split('|');units.append({'t':t,'d':d,'l':[]})
        elif k=='#L':
            i,q,name=v.split('|');cur={'id':i,'q':q,'name':name,'u':len(units)-1,'S':[],'E':[],'Q':[]};L.append(cur);units[-1]['l'].append(i)
        elif k in'SE':cur[k].append(v)
        elif k=='N' or k=='X':cur[k]=v
        elif k=='C':cur['C']=[x.strip() for x in v.split('>')];assert len(cur['C'])>=3,at
        elif k=='M':cur['M']=v.split('|');assert len(cur['M']) in(2,3),at
        elif k in'BT':cur[k]=v.split('||');assert len(cur[k])==2,at
        elif k=='Q':
            p=v.split('||');assert len(p)==5 and len(set(p[1:4]))==3,at;cur['Q'].append(p)
        else:sys.exit('? '+at)
for l in L:
    for k in'SNECXBT':assert l.get(k),(l['id'],k)
    assert len(l['Q'])==3,l['id']
    if len(l.get('M',[]))==2:print('M 只有兩格',l['id'])
    l.setdefault('M',['','',''])
ids={l['id'] for l in L};assert len(ids)==len(L)
T=[];seen={}
for l in open(C+'terms.txt'):
    if not l.strip():continue
    t,a,d,i=l.rstrip('\n').split('|');assert i in ids,l
    al=[x for x in a.split(',') if x]
    for x in[t]+al:assert x not in seen,('重複',x,seen.get(x),t);seen[x]=t
    T.append({'t':t,'a':al,'d':d,'l':i})
# 課綱：教科課（content/core）＋應用課（a/b.txt）排成六部
APP={l['id']:l for l in L};parts=[];AL=[];miss=[]
for l in open(C+'syllabus.txt'):
    l=l.rstrip('\n')
    if l.startswith('#P '):t,d=l[3:].split('|');parts.append({'t':t,'d':d,'l':[]})
    elif l.startswith('@ '):
        for i in l[2:].split():a=APP.pop(i);a['p']=len(parts)-1;a.pop('u');AL.append(a);parts[-1]['l'].append(i)
    elif l and l[0]!='#':
        i,t,m,g=l.split('|');f=C+'core/'+i+'.json'
        if not os.path.exists(f):miss.append(i);continue
        assert i not in ids,i
        d=json.loads(open(f).read().replace('甚麼','什麼').replace('爲','為').replace('裏','裡'));AL.append({'id':i,'k':1,'p':len(parts)-1,'q':d['q'],'name':t,'g':g,'m':m.split(),'S':d['fable'],'N':d['point'],'Q':d['quiz'],**({'refs':d['refs']} if d.get('refs') else {}),**{k:d[k] for k in('goals','sections','example','market','limits','summary','practice')}})
        parts[-1]['l'].append(i)
        for n,en,x in d['terms']:
            n=re.sub(r'\s*[（(].*?[)）]','',n).strip();en=en.strip()
            if n in seen or en.lower() in {k.lower() for k in seen}:continue
            seen[n]=n;al=[]
            if en and en!=n:seen[en]=n;al=[en]
            T.append({'t':n,'a':al,'d':x,'l':i,'x':1})
assert not APP,('應用課沒排進課綱',list(APP))
if miss:print('!! 未有教案',miss)
L=AL
while parts and not parts[-1]['l']:print('!! 暫時隱藏',parts.pop()['t'])
# 應用課的故事式講課（content/app）＋每堂的懸念題與記憶掛鉤（hooks.txt）
H={};h=None
for n,l in enumerate(open(C+'hooks.txt'),1):
    l=l.rstrip('\n');k,v=l[:1],l[2:]
    if re.match(r'#[a-z]',l):h=H[l[1:]]={};continue
    if not l or k=='#':continue
    if k=='?':
        h['g']=v.split('|');assert len(h['g'])==5 and len(set(h['g'][1:4]))==3,(n,l)
        z=[len(x) for x in h['g'][1:4]]
        if z[0]>1.7*max(z[1:])+2:print('正確選項太長',n,l)
    elif k=='=':h['m']=[x.split('>') for x in v.split(';')];assert 3<=len(h['m'])<=4 and all(len(x)==2 for x in h['m']),(n,l)
    elif k=='~':h['l']=v;assert len(v)<=24,(n,l)
    elif k=='!':h['x']=v
    else:sys.exit(f'? hooks {n}')
assert set(H)=={l['id'] for l in L},set(H)^{l['id'] for l in L}
for l in L:
    assert set(H[l['id']])==set('gmlx'),l['id'];l['H']=H[l['id']]
    if not l.get('k'):l['sections']=json.load(open(C+'app/'+l['id']+'.json'))['sections'];l.pop('E')
# 講課圖（content/figs/*.py）：每堂至少一幅
sys.path.insert(0,R+'/tools');import figs
FG=figs.load();assert set(FG)=={l['id'] for l in L},set(FG)^{l['id'] for l in L}
for l in L:
    l['F']=FG[l['id']];assert all(f['i']<len(l['sections']) for f in l['F']),l['id']
S=[]
for l in open(C+'scen.txt'):
    l=l.rstrip('\n')
    if l[:2]in('A ','B '):
        n,c,*r=l[2:].split('|');assert len(r)==5 and set(r)<={'升','跌','不定'},l
        S[-1]['r'].append({'n':n,'c':[x.strip() for x in c.split('>')],'m':r})
    elif l[:2]=='W ':S[-1]['w']=l[2:]
    elif l.strip():S.append({'t':l,'r':[]})
for s in S:assert len(s['r'])==2 and s.get('w'),s
N={'rows':[]}
for l in open(C+'now.txt'):
    if l.startswith('date '):N['date']=l[5:].strip()
    elif l.strip():N['rows'].append(l.rstrip('\n').split('|'));assert N['rows'][-1][3]in ids
D={'parts':parts,'lessons':L,'terms':T,'scen':S,'now':N}
json.dump(D,open(R+'/tools/all.json','w'),ensure_ascii=False)
open(R+'/site/data.js','w').write('export default '+json.dumps(D,ensure_ascii=False,separators=(',',':'))+'\n')
print(len(parts),'部',len(L),'課',sum(len(l['Q']) for l in L),'題',len(T),'詞',len(S),'情境')
