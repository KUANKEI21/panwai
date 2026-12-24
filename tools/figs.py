# 講課圖的寫法工具。內容在 content/figs/*.py；每幅：F(課id, 節, 標題, 圖, 圖說, 示意?)
import math,glob,os
OUT={}
def F(i,sec,t,g,c,sim=0):
    k,g=g;OUT.setdefault(i,[]).append({'i':sec,'t':t,'k':k,'g':g,'c':c,**({'sim':1} if sim else {})})
def num(v):return f'{v:,.10g}' if isinstance(v,(int,float)) else v
def tk(a):return[[x,num(x)] if not isinstance(x,(tuple,list)) else list(x) for x in a or[]]
def curve(f,a,b,n=48):return[[round(a+(b-a)*k/n,4),round(f(a+(b-a)*k/n),4)] for k in range(n+1)]
def S(n,p,c=0,d=None,at=None,k=0):return{'n':n,'p':[list(x) for x in p],'c':c,'d':(1 if c==1 else 2 if c>1 else 0) if d is None else d,**({'at':list(at)} if at else {}),**({'k':1} if k else {})}
def xy(xl,yl,xr,yr,s,p=(),xt=(),yt=(),v=(),h=(),b=()):
    assert xr[0]<xr[1] and yr[0]<yr[1]
    for q in s:
        for x,y in q['p']:assert xr[0]-1e-6<=x<=xr[1]+1e-6 and yr[0]-1e-6<=y<=yr[1]+1e-6,(yl,x,y)
    return'xy',{'xl':xl,'yl':yl,'xr':xr,'yr':yr,'s':s,'p':p,'xt':tk(xt),'yt':tk(yt),'v':v,'h':h,'b':b}
def bar(r,u=''):
    o=[]
    for x in r:
        n,v,*z=x;t=z[0] if z and isinstance(z[0],str) else None;c=[q for q in z if isinstance(q,int)]
        o.append([n,v,t or num(v if not isinstance(v,tuple) else v[1]-v[0])+u,c[0] if c else 0])
    return'bar',{'r':o}
def flow(s,loop=None):return'flow',{'n':s.split('>'),**({'loop':loop} if loop else {})}
def net(n,*e):
    for a,b,_ in e:assert a in n and b in n
    return'net',{'n':n,'e':e}
def stack(*c,u=''):return'stack',{'c':[[t,[[x[0],x[1],x[2] if len(x)>2 and isinstance(x[2],str) else num(x[1])+u,next((q for q in x[2:] if isinstance(q,int)),0)] for x in b]] for t,b in c]}
def tl(*e):return'tl',{'e':e}
def tab(h,*r):
    h=h.split('|');r=[x.split('|') for x in r];assert all(len(x)==len(h) for x in r),(h,r);return'tab',{'h':h,'r':r}
def ppl(*g):return'ppl',{'g':g}
# 供求圖：d、s 是新曲線的移動；bare 只畫一組
def sd(yl,xl,d=0,s=0,dn='需求',sn='供給',pts=()):
    ln=lambda f:[[q,f(q)] for q in range(0,101) if 6<=f(q)<=94 and 4<=q<=92]
    de=lambda k:ln(lambda q:100-q+k);su=lambda k:ln(lambda q:q-k)
    q0,p0=50,50;q1=(100+d+s)/2;p1=q1-s
    e=lambda a:[a[0],a[-1]]
    L=[S(dn if not d else '原'+dn,e(de(0)),0 if not d else 1),S(sn if not s else '原'+sn,e(su(0)),2 if not s else 1,at=(78,70) if s<0 else (54,85) if s else None)]
    if d:L.append(S('新'+dn,e(de(d)),0))
    if s:L.append(S('新'+sn,e(su(s)),2))
    P=[[50,50,'原來' if d or s else '均衡點','b' if d or s else 'r']]+([[q1,p1,'現在','t']] if d or s else [])
    return xy(xl,yl,(0,100),(0,100),L,list(pts) or P)
def load():
    g={k:v for k,v in globals().items() if not k.startswith('_')}
    for f in sorted(glob.glob(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/content/figs/*.py')):exec(compile(open(f).read(),f,'exec'),dict(g))
    return OUT
