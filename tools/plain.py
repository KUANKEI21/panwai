#!/usr/bin/env python3
# 通順化：免費模型（Magpie group/piliang：混元免費版 → MiniMax M3.1 Flash；慢慢跑，商湯會封號，不要用來跑批量）逐堂改寫，令中文讀得懂。plain.py <id…|core|app|all>；M＝模型、W＝並行、DRY=1 只存草稿到 $DRAFT
# 寓言、標題、概念、數字、正確答案不變；結果要過 check() 才寫檔。
import json,os,random,re,sys,threading,time,urllib.request
from concurrent.futures import ThreadPoolExecutor,as_completed
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C=R+'/content/';M=os.environ.get('M','group/piliang').split(',');DR=os.environ.get('DRAFT','')
sys.path.insert(0,R+'/tools');import core
GUIDE='''你是中文編輯，也是很會講課的經濟學老師。下面是一堂課的講義（JSON）。學生反映：「有些看不懂，像『線內』『線外』完全不知道在說什麼，句子也不通順。」請把整堂課改寫成一讀就懂、通順自然的中文。學生是聰明的成年人，做期貨即日交易，沒有上過經濟課。

【一定要做】
1. 每個詞第一次出現時，先講清楚它是什麼，再使用。圖上的東西要先說明橫軸、直軸和每一點代表什麼，才可以說「曲線以內的點」「曲線以外的點」。不可以突然說「那條線」「線內」「左邊平右邊陡」。
2. 句子要完整：有主語、有動詞，看得出誰做了什麼、為什麼。用「因為、所以、但是、例如、也就是說」把句子連起來。不要一串三五個字的碎句，也不要故作深沉的短句。
3. 不可以跳步。每一個數字都要讓讀者看得出從哪裡來；原文漏了中間步驟就補上算式。
4. 「它」「這個」「那筆錢」指的是什麼要一看就知道，否則直接寫出名稱。同一樣東西全課只用一個名稱。
5. 用到寓言人物時，先用一句話交代情況，再講道理（直接講人物和事情，不要寫「寓言裡的情況是」）。講圖上的曲線時，先說橫軸和直軸，再說曲線向哪邊斜。比喻講完，要用普通話語把道理直接說一次。
6. 用標準的繁體中文書面語。經濟名詞用港澳譯名（通脹、聯儲局、加息、減息、期權、孳息率）。不可以有廣東話說法：「蝕」寫「虧損」，「計」寫「計算」，「幾多」寫「多少」，「一齊」寫「一起」，「落手」寫「動手」，「平倉」可以保留。不可以用簡體字、markdown、感嘆號。
7. 刪掉寫作時的內部用語，例如「原文說」「教科書原文」「骨架」。
8. 「你可能會想……但是……」全課最多用一次，其餘改成直接說明。
9. 小標題要是一句看得懂的完整說法，單獨讀也明白。
10. 語氣親切、具體，保留有用的例子；不可以變成百科全書式的定義，也不可以加入寓言和講義沒有的史實、統計或新例子。

11. 簡潔。改寫後的長度大約是原文的 1 至 1.3 倍，只在需要解釋時才加字。一句話最多約 45 字，太長就分開。同一個解釋只講一次，後面直接用那個名稱；不要反覆用「也就是說」重複剛說過的話。
12. 小標題最多 24 字；summary 每項最多 50 字；goals 每項最多 35 字，以「能」開頭；terms 的解釋最多 45 字，離開這一課單獨看也要明白，不要提寓言人物。
13. 小測和練習的題目要單獨讀也看得懂：寫清楚情境和所問的是什麼。

【不可以改】
- 所有數字、算式結果、因果方向、年份、人名。
- JSON 的結構：欄位名稱、陣列的數目和次序。小測每題第 2 項是正確答案，第 3、4 項是錯誤答案，次序和對錯不變，三個選項長度相近。
- terms 每項的第 1 項（名詞）和第 2 項（英文）。
- 不要改變每一題考的內容。

【示範】
改寫前（看不懂）：「他也可以各做一半，合計五十二點五元，時間一滴不漏，這一點在線上。線上是做得到的極限。線內是浪費。線外是做不到。」
改寫後（看得懂）：「把阿土的選擇畫成一張圖：橫軸是他做了多少張椅，直軸是他修了多少扇門。三小時全部做椅，是圖上的一點；全部修門，是另一點；一半時間做椅、一半時間修門，又是一點。把這些點連起來，就是『生產可能曲線』，它代表阿土用盡三小時所能做到的最好成績。如果他發呆了半小時，做出來的椅和門都會比較少，那一點就落在曲線以內，表示有時間被浪費了。如果他想做一張椅又修一扇門，總共要六小時，那一點就落在曲線以外，表示今天無論如何都做不到。」

只輸出改寫後的完整 JSON，不要加任何說明。
'''
SEM={}
OFF=set()   # 額度用到上限的供應商
def ask(p,ms=None):
    """逐個模型試；429 就等，不立刻轉去較耗額度的模型"""
    for m in ms or M:
        v=m.split('/')[0];sem=SEM.setdefault(v,threading.Semaphore(2))
        for k in range(3):
            if v in OFF:break
            with sem:
                try:
                    q=urllib.request.Request('http://127.0.0.1:3425/v1/chat/completions',json.dumps({'model':m,'messages':[{'role':'user','content':p}],'max_tokens':48000,'reasoning_effort':'low'}).encode(),{'Content-Type':'application/json','Authorization':'Bearer x'})
                    r=json.load(urllib.request.urlopen(q,timeout=420));t=r['choices'][0]['message']['content'] or '';USE.append((m,r.get('usage',{}).get('completion_tokens',0)))
                    if t:return S2T.convert(t) if S2T else t
                except Exception as e:
                    ERR.append(m+' '+repr(e)[:90])
                    if getattr(e,'code',0) not in(429,503):break
                time.sleep((20+random.random()*20)*(k+1))   # 被限流就慢下來，不可硬闖
    raise RuntimeError('免費模型暫時用不到')
USE=[];ERR=[]
class S2T:   # 只換 core.SIMP 裡的簡體字
    T=str.maketrans(dict(zip('这个们时会对说为来发现经济价格货币银债势钱买卖产业险应该过还没关开难长从报务习证资额','這個們時會對說為來發現經濟價格貨幣銀債勢錢買賣產業險應該過還沒關開難長從報務習證資額')))
    convert=staticmethod(lambda t:t.translate(S2T.T))
NAME={'線內':'曲線以內','線外':'曲線以外','向上':'曲線向上傾斜','平坦':'曲線平坦','中間凸起':'曲線中間凸起','工資與價錢黏住':'工資與價格黏性','過期價':'過時價格','價錢':'價格'}
D9={c:i for i,c in enumerate('零一二三四五六七八九')};D9['兩']=2
def cn(s):
    t=0;b=0;n=0
    for c in s:
        if c in D9:n=D9[c]
        elif c=='萬':t=(t+b+n)*10000;b=n=0
        else:b+=(n or 1)*{'十':10,'百':100,'千':1000}[c];n=0
    return t+b+n
def nums(o,small=False):
    s=re.sub(r'(?<=\d),(?=\d{3}(?!\d))','','\n'.join(strs(o))).replace('−','-');a={float(x) for x in re.findall(r'\d+(?:\.\d+)?',s)}
    for x,y in re.findall(r'(?<![零一二兩三四五六七八九十百千萬])([零一二兩三四五六七八九十][零一二兩三四五六七八九十百千萬]*)(?:點([零一二三四五六七八九]+))?',s):
        try:a.add(float(str(cn(x))+('.'+''.join(str(D9[c]) for c in y) if y else '')))
        except Exception:pass
    return a
def strs(o):
    if isinstance(o,str):yield o
    else:
        for x in(o.values() if isinstance(o,dict) else o):yield from strs(x)
CANTO=re.compile('蝕|幾多|一齊|落手|計出|嘅|咗|喺|唔|哋|啲|嚟')
def shape(a,b,p=''):
    if type(a)!=type(b):return [p+' 類型不同']
    if isinstance(a,dict):return ([p+' 欄位不同'] if set(a)!=set(b) else [e for k in a for e in shape(a[k],b[k],p+'/'+k)])
    if isinstance(a,list):
        if p.endswith('/p'):return [] if 1<len(b)<8 and all(isinstance(x,str) and x for x in b) else [p+' 段落有誤']
        return [f'{p} 應有 {len(a)} 項，現在 {len(b)} 項'] if len(a)!=len(b) else [e for i,(x,y) in enumerate(zip(a,b)) for e in shape(x,y,f'{p}/{i}')]
    return [] if b.strip() or not a.strip() else [p+' 空白']
EXPR=re.compile(r'(?:^|(?<=[\u4e00-\u9fff，。：:、；「」\n]))\s*([\d.(-][\d.+\-×÷*/() ]*[+\-×÷*/][\d.+\-×÷*/() ]*=\s*-?\d+(?:\.\d+)?)(?![\d%.]*\s*[+\-×÷*/^=%])')
def sums(x):
    x=re.sub(r'(?<=\d),(?=\d{3}(?!\d))','',x.replace('−','-').replace('（','(').replace('）',')').replace('－','-'));return core.calc([m for m in EXPR.findall(x) if m.count('(')==m.count(')')])
def sbad(x,p=''):
    e=core.common(x);h=sorted(set(CANTO.findall(x)))
    if h:e.append('有廣東話用字：'+'、'.join(h))
    h=[w for w in('原文','骨架','線內','線外','**') if w in x]
    if h:e.append('不可出現：'+'、'.join(h))
    if len(x)>40 and p.endswith('/h'):e.append('小標題太長，最多 24 字')
    if len(x)>90 and '/summary' in p:e.append('重點太長，最多 50 字')
    if '|' in x or '\n#' in x:e.append('不可有 | 或 #')
    return e+sums(x)
def leaves(o,p=''):
    if isinstance(o,str):yield p,o
    else:
        for k,x in(o.items() if isinstance(o,dict) else enumerate(o)):yield from leaves(x,f'{p}/{k}')
def put(o,p,v):
    ks=p.split('/')[1:]
    for k in ks[:-1]:o=o[int(k) if isinstance(o,list) else k]
    o[int(ks[-1]) if isinstance(o,list) else ks[-1]]=v
def block(p):
    m=re.match(r'(/sections/\d+|/practice/\d+|/quiz/\d+|/Q/\d+|/example|/[^/]+)',p);return m[1]
def check(a,b):
    """回傳 (整體問題, {區塊: [問題]})"""
    e=shape(a,b)
    if e:return e[:8],{}
    F={}
    for p,x in leaves(b):
        for y in sbad(x,p):F.setdefault(block(p),[]).append(y)
    nb=nums(b);A={}
    for p,x in leaves(a):A.setdefault(block(p),[]).append(x)
    for p,v in A.items():
        m=sorted(x for x in nums(v)-nb if x>12)
        if m:F.setdefault(p,[]).append('漏了原有數字：'+'、'.join(f'{x:g}' for x in m[:12]))
    for k in('quiz','Q'):
        for j,q in enumerate(b.get(k,[])):
            if len(set(q[1:4]))<3:F.setdefault(f'/{k}/{j}',[]).append('三個選項不可重複')
    for j,(x,y) in enumerate(zip(a.get('terms',[]),b.get('terms',[]))):y[0],y[1]=x[0],x[1]
    la,lb=len(''.join(strs(a))),len(''.join(strs(b)))
    return ([f'縮短太多（{la}→{lb} 字），不可刪走原有的道理'] if lb<.75*la else [f'太長（{la}→{lb} 字），要精簡到 1.3 倍以內'] if lb>1.75*la+150 else []),F
def parse(t):
    t=re.sub(r'^.*</think>','',t,flags=re.S);m=re.search(r'\{.*\}',t,re.S)
    return json.loads(re.sub(r',(\s*[\]}])',r'\1',m[0]),strict=False)
def rewrite(src,ctx):
    base=GUIDE+'\n=== 參考（學生已讀過；不用輸出，不可改動） ===\n'+ctx+'\n\n=== 要改寫的 JSON ===\n'+json.dumps(src,ensure_ascii=False);o=None;log=[];note=''
    for k in range(3):
        try:
            o=parse(ask(base+note))
            for x in o.get('sections',[]):   # 有時把段落黏成一條字串
                if isinstance(x.get('p'),str):x['p']=[y.strip() for y in x['p'].split('\n') if y.strip()]
                if len(x['p'])==1:
                    y=x['p'][0];m=[z.end() for z in re.finditer('。',y)];c=min(m,key=lambda z:abs(z-len(y)//2),default=0);x['p']=[y[:c],y[c:]] if 0<c<len(y) else x['p']
            g,F=check(src,o)
        except Exception as x:o=None;g=['不是有效 JSON：'+str(x)[:80]];F={}
        if not g:break
        log.append(g);note='\n\n=== 上一次的問題，今次要避免 ===\n'+'\n'.join(g)
        if k==2 and (o is None or '長' not in g[0]):return None,log
    for k in range(2):   # 只修有問題的區塊
        if not F:return o,log
        log.append(F);G=lambda d,p:eval('d'+''.join('['+(x if x.isdigit() else repr(x))+']' for x in p.split('/')[1:]))
        q={p:{'原文':G(src,p),'現在':G(o,p),'問題':e} for p,e in F.items()}
        try:
            n=parse(ask(GUIDE.rsplit('只輸出',1)[0]+'\n下面幾個區塊已改寫過，但仍有問題。逐個修正，輸出 JSON 物件：鍵照抄，值是修正後的「現在」，結構相同。只輸出 JSON。\n'+json.dumps(q,ensure_ascii=False)))
            for p in F:
                if p in n and not shape(G(o,p),n[p],p):put(o,p,n[p])
        except Exception as x:log.append(repr(x)[:80])
        g,F=check(src,o)
    return o,log+(['!! 留待人手：',F] if F else [])
PARTS=(('goals','sections','summary'),('example','market','limits'),('terms','practice','quiz'));KEYS=('summary','goals','sections','example','market','limits','terms','practice','quiz')
def repair(src,o,notes):
    """按讀者指出的句子改；notes＝['「原句」｜原因']"""
    F={}
    for n in notes:
        k=re.sub(r'\W','',n.split('｜')[0])[:14]
        for p,x in leaves(o):
            if len(k)>5 and k in re.sub(r'\W','',x):F.setdefault(block(p),[]).append('讀者看不懂：'+n);break
    if not F:return o,0
    G=lambda d,p:eval('d'+''.join('['+(x if x.isdigit() else repr(x))+']' for x in p.split('/')[1:]))
    q={p:{'現在':G(o,p),'問題':e} for p,e in F.items()};new=json.loads(json.dumps(o))
    try:n=parse(ask(GUIDE.rsplit('只輸出',1)[0]+'\n下面幾個區塊仍有讀者看不懂的句子。先判斷讀者說得對不對；對的才改，其餘照抄。補上缺少的解釋或步驟，不要改變數字和道理。輸出 JSON 物件：鍵照抄，值是修正後的「現在」，結構相同。只輸出 JSON。\n'+json.dumps(q,ensure_ascii=False)))
    except ValueError:print('  修正：不是有效 JSON',flush=True);return o,0
    c=0
    for p in F:
        if p in n and not shape(G(o,p),n[p],p):
            t=json.loads(json.dumps(new));put(t,p,n[p]);g,E=check(src,t)
            if not g and len(sum(E.values(),[]))<=len(sum(check(src,new)[1].values(),[])):new=t;c+=1
            else:print('  修正未採用',p,g,E.get(p),flush=True)
    return new,c
def app():
    o={};cur=None
    for f in('a.txt','b.txt'):
        for l in open(C+f):
            l=l.rstrip('\n');k,_,v=l.partition(' ')
            if k=='#L':cur=v.split('|')[0];o[cur]={'f':f,'q':v,'S':[],'d':{'E':[],'Q':[]}}
            elif not k or k=='#U':continue
            elif k=='S':o[cur]['S'].append(v)
            elif k=='E':o[cur]['d']['E'].append(v)
            elif k=='Q':o[cur]['d']['Q'].append(v.split('||'))
            elif k=='C':o[cur]['d']['C']=[x.strip() for x in v.split('>')]
            elif k in'BT':o[cur]['d'][k]=v.split('||')
            elif k=='M':o[cur]['d'][k]=v.split('|')
            else:o[cur]['d'][k]=v
    return o
def one(i):
    if i in APPS:
        a=APPS[i];o,log=rewrite(a['d'],a['q']+'\n'+'\n'.join(a['S'])+'\n（欄位：N 概念、E 解釋、C 因果鏈每步一個短語、M 對納指／黃金／比特幣的影響、X 例外、B 新聞原句＋解讀（新聞原句不改）、T 問題＋答案、Q 小測）')
        if o and any(re.search(r'[|>\n]',s) for s in strs(o)):o=None;log.append('含有分隔符號')
    else:
        d=json.load(open(f'{C}core/{i}.json'))
        for x in d['terms']:x[0]=NAME.get(x[0],x[0])
        fb=d['q']+'\n'+'\n'.join(d['fable'])+'\n概念：'+d['point'];lec=fb+'\n'+'\n'.join(x for s in d['sections'] for x in(s['h'],*s['p']))
        with ThreadPoolExecutor(3) as ex:rs=list(ex.map(lambda k:rewrite({x:d[x] for x in k},fb if 'sections' in k else lec),PARTS))
        o={k:d[k] for k in('q','fable','point')} if all(r[0] for r in rs) else None;log=[r[1] for r in rs if r[1]]
        if o:
            for r in rs:o.update(r[0])
    if o:json.dump(o,open((DR or C+'core')+f'/{i}.json','w'),ensure_ascii=False,indent=1)
    return i,bool(o),log
APPS=app()
if __name__=='__main__':
    cs=sorted(x[:-5] for x in os.listdir(C+'core'));a=sys.argv[1:];ids=cs+list(APPS) if a==['all'] else cs if a==['core'] else list(APPS) if a==['app'] else a
    if len(a)==1 and a[0] in('all','core','app'):ids=[i for i in ids if not os.path.exists(DR+f'/{i}.json')]
    t0=time.time()
    with ThreadPoolExecutor(6) as ex:
        for f in as_completed([ex.submit(one,i) for i in ids]):
            i,ok,log=f.result();print(f'[{time.time()-t0:.0f}s]',i,'OK' if ok else '!! 失敗',json.dumps(log,ensure_ascii=False)[:600],flush=True)
    from collections import Counter
    print('用量',sum(n for _,n in USE),Counter(m for m,_ in USE),'錯誤',Counter(ERR).most_common(5))
