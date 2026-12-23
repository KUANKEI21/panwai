#!/usr/bin/env python3
# DeepSeek 備課：core.py <id…|all>；教科書原文在 $BOOKS。三步：寓言→講課→出題，每步各自檢查；再盲做＋審稿＋只換錯句。
import ast,json,os,random,re,subprocess,sys,time
import xml.etree.ElementTree as E
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=os.environ.get('BOOKS','/tmp/claude-501/books');OUT=R+'/content/core/'
SY=[];part=''
for l in open(R+'/content/syllabus.txt'):
    l=l.rstrip('\n')
    if l.startswith('#P '):part=l[3:].split('|')[0]
    elif l and l[0] not in'#@':
        i,t,m,g=l.split('|');SY.append(dict(id=i,t=t,m=m.split(),part=part))
FB={}
for l in open(R+'/content/fables.txt'):
    l=l.rstrip('\n');k,v=l[:1],l[1:].strip()
    if k=='#':i,q=v.split('|');cur=FB[i]={'q':q,'fable':[],'point':'','K':[]}
    elif k=='S':cur['fable'].append(v)
    elif k=='N':cur['point']=v
    elif k=='K':cur['K']=v.split('|')
def ds(p,r0='none'):
    for k in range(3):
        try:
            r=subprocess.run(['hermes','--ignore-rules','--reasoning',r0,'-t','','-z',p],capture_output=True,text=True,timeout=330)
            if len(r.stdout.strip())>1:return r.stdout
        except subprocess.TimeoutExpired:pass
        time.sleep(4)
    return ''
def text(m):
    repo='osbooks-principles-economics-bundle' if m[0]=='e' else 'osbooks-principles-finance'
    r=E.parse(f'{B}/{repo}/modules/m{m[1:]}/index.cnxml').getroot();o=[]
    def w(e):
        t=e.tag.split('}')[-1]
        if t in('metadata','exercise','media'):return
        if t in('para','title','item','caption','entry'):
            s=' '.join(''.join(e.itertext()).split());o.append(('\n## ' if t=='title' else '')+s);return
        for c in e:w(c)
    w(r);return '\n'.join(o)[:24000]
SIMP=set('这个们时会对说为来发现经济价格货币银债势钱买卖产业险应该过还没关开难长从报务习证资额')-set('個時會對說為來發現經濟價格貨幣銀債勢錢買賣產業險應該過還沒關開難長從報務習證資額')
JARGON='成本 利潤 需求 供給 均衡 利率 通脹 通貨膨脹 貼現 折現 彈性 回報率 機會成本 資產 負債 估值 槓桿 對沖 流動性 GDP 央行 赤字 標準差 相關係數 競爭優勢 比較優勢 邊際 生產力 衰退 市場'.split()
def common(s):
    e=[];c={x for x in s if x in SIMP}
    if c:e.append('有簡體字：'+''.join(sorted(c)))
    if re.search('[嘅咗喺唔哋啲嚟]',s):e.append('有粵語口語字，要用書面語')
    if re.search(r'[。，]{2,}',s):e.append('重複標點')
    return e
def blocks(t):
    o=[];
    for l in t.split('\n'):
        l=l.strip()
        m=re.match(r'^[#\s]*[\[【](標題|概念|寓言|目標|節|例題|步驟|答案|市場|限制|重點|算式|名詞|練習|答|小測|對|錯|解)[\]】]\s*[:：]?\s*(.*)$',l)
        if m:o.append([m[1],[m[2]] if m[2] else []])
        elif l and o:o[-1][1].append(re.sub(r'^(?:[-•・]\s+|\d+[、．)）]\s*|\d+\.\s+)','',l) if o[-1][0]=='算式' else re.sub(r'^(?:[-•・]|\d+[、．)）]|\d+\.(?!\d))\s*','',l.replace('**','')))
    return o
def num(x):
    # 只准數字和 + - * / **；全部用浮點數，次方有上限，避免巨大整數卡死
    O={ast.Add:lambda a,b:a+b,ast.Sub:lambda a,b:a-b,ast.Mult:lambda a,b:a*b,ast.Div:lambda a,b:a/b}
    def w(n):
        if isinstance(n,ast.Constant) and type(n.value) in(int,float):return float(n.value)
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):return -w(n.operand) if isinstance(n.op,ast.USub) else w(n.operand)
        if isinstance(n,ast.BinOp):
            a,b=w(n.left),w(n.right)
            if isinstance(n.op,ast.Pow):
                if abs(b)>400 or (a<0 and b!=int(b)):raise ValueError('次方超出範圍')
                return a**b
            if type(n.op) in O:return O[type(n.op)](a,b)
        raise ValueError('不支援的算式')
    return w(ast.parse(x.strip(),mode='eval').body)
def calc(ls):
    e=[]
    for l in ls:
        l2=re.sub(r'（[^）]*）|[$元%％]*\s*$','',l);q=[y.strip() for y in re.split(r'[=≈]',l2) if y.strip()]
        if len(q)<2:continue
        x=q[0].replace('×','*').replace('÷','/').replace('−','-').replace('^','**').replace(',','').replace('$','');x=re.sub(r'(\d+(?:\.\d+)?)\s*%',r'(\1/100)',x)
        v=q[-1].replace(',','').replace('$','').replace('−','-').strip()
        if not re.fullmatch(r'[\d.+\-*/() ]+',x) or len(x)>200 or re.search(r'\*\*\s*\d{3,}',x) or not re.fullmatch(r'-?\d+(\.\d+)?',v):continue
        try:a=num(x);v=float(v)
        except Exception:continue
        # 容許四捨五入和百分比寫法
        if not any(abs(a*k-v)<=max(.008*abs(a*k),.006) for k in(1,100)):e.append(f'計錯：{l}，正確是 {a:.4f}，正文也要一起改')
    return e
SAMPLE='''【示範：另一堂課的其中一節，學它的節奏和語氣，不要抄內容】
[節] 傘價告訴你的不是天氣，是人有多怕
回到那間傘店。早上十點，天還是藍的，傘已經由十七元賣到四十元。如果你只看價錢，會以為外面在下大雨。你推門出去，一滴水都沒有。
你可能會想，那是老闆亂開價。但是每一把都賣得出去。買的人不是買一塊布，是買「萬一下雨，我不會濕」這份安心。越多人怕，這份安心就越貴。
你在盤面上見過同一件事。股市跌的時候，有人急着替手上的股票買保險，不問價，只求買到。保險的價錢被推高，把它換算成一個數字，就是你每天在簡報見到的 VIX，恐慌指數（volatility index）。
所以 VIX 升到 40，它沒有說「明天會跌」。它只是說，今天有很多人願意付四十元買一把傘。
'''
TONE='''語氣：一位很會講課的老師坐在對面跟他聊，不是教科書。
- 先有畫面，後有名詞。每一節用場面、問題或意外開頭，不可用定義開頭。
- 用「你」。用他熟悉的事打比方：掛單、停損、滑價、追價、爆倉。
- 在他快要想錯的地方停一停：「你可能會想……，但是……」。
- 句子短，一句一件事。同一個東西始終用同一個名稱。寧願少講，講到他能轉述給朋友。
- 不可有「所謂」「是指」「綜上所述」「可分為以下」這種腔調。不說笑話、不喊口號、不用感嘆號。
- 繁體中文書面語，港澳用詞（通脹、聯儲局、加息、減息）。不可用簡體字和粵語口語字。不可用 markdown 粗體。
'''
WHO='學生是全職即日交易者（納指期貨、黃金、比特幣），技術分析熟練，從沒上過經濟課。\n'
def f2(x,d,base,prev,nxt):
    return f'''{WHO}你現在為他講「{x['t']}」這一堂。他剛讀完下面的寓言，知道了概念。寓言已定稿，不可改動裡面的人物、數目和情節。請接着寓言的人物和場面講下去，並且跟着【講課骨架】的次序和數字，把每一點講透。骨架的數字已驗算，照用。
之前已教：{prev}。之後才教：{nxt}。內容根據教科書原文，按它的教學次序，但用自己的話和例子，不可逐句翻譯。原文裡「目前」的數據已過時，不要當成現在；歷史數字要寫明年份，而且只可用原文有的。不要寫原文沒有的史實或統計。

{TONE}
{SAMPLE}
只按這個格式輸出，由 [目標] 開始（[節] 要有 4–5 個，每節 2–4 段，每段 60–140 字，全部合計 1,200–1,900 字）：
[目標]
3 行，每行「能……」
[節] 小標題，直接寫這一節的結論，要口語
每段一行
[例題] 一道有場面的題目，盡量有數字，資料要齊全
[步驟]
每步一行，寫出算式和理由
[答案] …
[重點]
4 行，每行一個一定要記住的重點
[市場] 一段，3–5 句：這個道理怎樣幫他看懂納指、黃金或比特幣。語氣保守，不可作買賣建議
[限制] 一段：這個道理在現實裡什麼時候不成立，為什麼
[算式]
把講課和例題用過的每條算式寫成「算式 = 數值」一行一條，只可用數字和 + - * / ** ( )；沒有就寫「無」

=== 寓言 ===
{d['q']}
{chr(10).join(d['fable'])}
概念：{d['point']}
=== 講課骨架 ===
{chr(10).join('- '+k for k in FB[x['id']]['K'])}
=== 教科書原文（用來核對和補充） ===
{base}'''
def f3(x,d):
    return f'''{WHO}他剛上完「{x['t']}」這一堂，講義在下面。請出題。只考講義教過的。題目用小場面來問，不要考背定義。

{TONE}
只按這個格式輸出：
[名詞] 中文名|英文|一句白話解釋
（4–7 個 [名詞]，每個一行）
[練習] 思考題
[答] 完整參考答案
（剛好 3 組 [練習]＋[答]。資料要齊全，數字用阿拉伯數字，至少一題要動手計，答案列出算式）
[小測] 題目
[對] 正確選項
[錯] 錯誤選項
[錯] 錯誤選項
[解] 為什麼對，最像的錯在哪裡
（剛好 6 組。[小測] 是一句完整的問題，選項直接回答它，每個選項 30 字以內。只可有一個答案成立；三個選項長度相近，不可寫「A」「B」編號；錯的選項是初學者真會犯的誤解）
[算式]
練習和小測用過的每條算式「算式 = 數值」，一行一條；沒有就寫「無」

=== 講義 ===
{lec(d)}'''
def lec(d):return '\n'.join([d['q'],*d['fable'],d['point'],*[y for s in d['sections'] for y in(s['h'],*s['p'])],'例題：'+d['example']['q'],*d['example']['steps'],d['example']['a'],d['market'],d['limits']])
def p2(t,d):
    bl=blocks(t);b=dict(bl);e=[k for k in('目標','例題','步驟','答案','重點','市場','限制') if not b.get(k)]
    if e:return ['缺 ['+'] ['.join(e)+']']
    S=[{'h':v[0],'p':v[1:]} for k,v in bl if k=='節' and len(v)>1];n=sum(len(p) for s in S for p in s['p'])
    d.update(summary=b['重點'][:5],goals=b['目標'][:4],sections=S,example={'q':'\n'.join(b['例題']),'steps':b['步驟'],'a':'\n'.join(b['答案'])},market=''.join(b['市場']),limits=''.join(b['限制']))
    if not 3<=len(S)<=6:e.append(f'[節] 要 4–5 個，每個下面要有正文，現在 {len(S)}')
    if n<900:e.append(f'講課正文只有 {n} 字，要 1,200 以上')
    h=[w for w in('所謂','綜上所述','可分為以下','可以分為以下') if w in t]
    if h:e.append('教科書腔：'+'、'.join(h))
    return e+calc(b.get('算式',[]))+common(t)
def p3(t,d):
    bl=blocks(t);T=[];P=[];Q=[];C=[]
    for k,v in bl:
        s='\n'.join(v)
        if k=='名詞':T+=[[y.strip() for y in l.split('|')] for l in v if l.count('|')==2]
        elif k=='練習':P.append([s])
        elif k=='答' and P:P[-1].append(s)
        elif k=='小測':Q.append([s])
        elif k in('對','錯','解') and Q:Q[-1].append(s)
        elif k=='算式':C=v
    d.update(terms=T,practice=[p for p in P if len(p)==2],quiz=[q for q in Q if len(q)==5 and len(set(q[1:4]))==3]);e=[]
    if not 3<=len(T)<=9:e.append('[名詞] 要 4–7 個')
    if len(d['practice'])<3:e.append('[練習]＋[答] 要 3 組')
    if len(d['quiz'])<6:e.append('[小測] 要剛好 6 組，每組齊 [對][錯][錯][解]，三個選項不可相同')
    d['quiz']=d['quiz'][:6];return e+calc(C)+common(t)
def step(ask,parse,d,log):
    t='';a=ask
    for k in range(4):
        t=ds(a,'low');e=parse(t,d)
        if not e:return True
        log.append(e);a=ask+'\n\n=== 你上一稿 ===\n'+t+'\n\n=== 上一稿的問題，改好後按同一格式重新輸出全部 ===\n'+'\n'.join(e)
    return False
def one(i):
    n=[x['id'] for x in SY].index(i);x=SY[n];src='\n\n'.join(text(m) for m in x['m']);d={k:FB[i][k] for k in('q','fable','point')};log=[]
    names=[y['t'] for y in SY]
    if not step(f2(x,d,src,'、'.join(names[max(0,n-12):n]) or '無，這是第一堂','、'.join(names[n+1:n+4]) or '無'),p2,d,log):return i,'失敗2',log
    if not step(f3(x,d),p3,d,log):return i,'失敗3',log
    log=[]
    rs=random.Random(i);K=[];T=[]
    for j,q in enumerate(d['quiz']):
        o=q[1:4];rs.shuffle(o);K.append('ABC'[o.index(q[1])]);T.append(f"{j+1}. {q[0]}\n"+'\n'.join('  '+'ABC'[a]+'. '+y for a,y in enumerate(o)))
    J=json.dumps(d,ensure_ascii=False,indent=0)
    with ThreadPoolExecutor(2) as ex:
        a1=ex.submit(ds,'逐題作答。每題一行：「題號 字母」。若有多於一個選項成立或題目有歧義，在行尾加「# 原因」。只輸出答案行。\n\n'+'\n'.join(T),'low')
        a2=ex.submit(ds,'你是嚴格的經濟學審稿人。下面有教科書原文和一份中文教案。只找：事實或數字錯、因果方向錯、計算錯、和原文矛盾、和寓言的人物數目對不上、參考答案錯、句子不通或看不懂。文風和補充建議不要提。每項一行「原句｜錯在哪｜改成什麼」。最多 8 項，最嚴重的先寫。沒有就只寫「無」。\n\n=== 原文 ===\n'+src+'\n\n=== 教案 ===\n'+J,'low')
        a1,a2=a1.result(),a2.result()
    got={int(m[1]):(m[2],m[3]) for m in re.finditer(r'^\s*(\d)[.、:： ]+\s*([ABC])(.*)$',a1,re.M)}
    iss=[f"小測第{j+1}題「{d['quiz'][j][0]}」：盲做的人選了別的答案或覺得有歧義（{got.get(j+1)}），改寫令答案唯一" for j in range(6) if j+1 in got and (got[j+1][0]!=K[j] or '#' in got[j+1][1])]
    if len(got)<6:log.append('!! 盲測不完整')
    if not a2.strip():log.append('!! 審稿沒回應')
    iss+=[y.strip() for y in a2.split('\n') if y.count('｜')>=2]
    save=lambda:json.dump(d,open(OUT+i+'.json','w'),ensure_ascii=False,indent=1);save()
    if not iss:return i,'OK',log
    log.append(iss)
    t=ds('下面是一份教案和審稿意見。逐項判斷意見是否正確，不正確就忽略。正確的給出替換，保持原來生動的語氣；寓言裡不可加入術語。只按這個格式輸出，每項三行，沒有就寫「無」：\n<<<\n教案裡的原句（逐字照抄，不可跨段，要足夠長令它只出現一次）\n===\n新句\n>>>\n\n=== 意見 ===\n'+'\n'.join(iss)+'\n\n=== 教案 ===\n'+J,'low')
    n=0;miss=[];txt=json.dumps(d,ensure_ascii=False);fs=d['q']+''.join(d['fable'])
    for a,b in re.findall(r'<<<\s*\n(.*?)\n\s*===\s*\n(.*?)\n\s*>>>',t,re.S):
        a,b=a.strip().strip('"'),b.strip().strip('"');A,B2=[json.dumps(q,ensure_ascii=False)[1:-1] for q in(a,b)]
        if txt.count(A)!=1 or common(b) or a in fs or a==d['point']:miss.append([a,b]);continue
        txt=txt.replace(A,B2);n+=1
    d=json.loads(txt)
    if any(len(set(q[1:4]))<3 for q in d['quiz']):log.append('!! 修訂後選項重複')
    save();log.append(f'改了 {n} 處')
    if miss:log.append(['!! 未套用',miss])
    return i,'修訂後',log
if __name__=='__main__':
    ids=[x['id'] for x in SY if not os.path.exists(OUT+x['id']+'.json')] if sys.argv[1]=='all' else sys.argv[1:]
    t0=time.time();from concurrent.futures import as_completed
    with ThreadPoolExecutor(int(os.environ.get('W','12'))) as ex:
        for f in as_completed([ex.submit(one,i) for i in ids]):
            try:i,s,l=f.result()
            except Exception as e:print('!! 例外',repr(e)[:300],flush=True);continue
            print(f'[{time.time()-t0:.0f}s]',i,s,json.dumps(l,ensure_ascii=False),flush=True)
