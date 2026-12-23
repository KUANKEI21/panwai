#!/usr/bin/env python3
# 全程：run.py 會先改寫再驗收。驗收：由另一個模型扮學生讀一遍，指出看不懂的句子，再盲做小測。reader.py <資料夾> [id…]
import json,os,re,sys,random
RM=['group/piliang']
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import plain
from concurrent.futures import ThreadPoolExecutor,as_completed
D=sys.argv[1];ids=sys.argv[2:] or sorted(x[:-5] for x in os.listdir(D) if x.endswith('.json'))
def one(i):
    n=json.load(open(f'{D}/{i}.json'));ap=i in plain.APPS
    fb=plain.APPS[i]['q']+'\n'+'\n'.join(plain.APPS[i]['S']) if ap else n['q']+'\n'+'\n'.join(n['fable'])+'\n'+n['point'];qs=n['Q' if ap else 'quiz'];r=random.Random(i);T=[];K=[]
    for j,q in enumerate(qs):
        o=list(q[1:4]);r.shuffle(o);K.append('ABC'[o.index(q[1])]);T.append(f'{j+1}. {q[0]}\n'+'\n'.join('ABC'[a]+'. '+x for a,x in enumerate(o)))
    src=json.loads(json.dumps(plain.APPS[i]['d'])) if ap else {k:v for k,v in json.load(open(plain.C+f'core/{i}.json')).items() if k in plain.KEYS}
    for x in src.get('terms',[]):x[0]=plain.NAME.get(x[0],x[0])
    body={k:v for k,v in n.items() if k not in('quiz','Q','q','fable','point')}
    t=plain.ask('你做期貨即日交易（納指期貨、掛單、滑價、市價單、平倉這類詞你都懂），但沒有上過經濟課，中文很好。讀下面這一堂課，做兩件事。\n一、找出真正有問題的句子：和【改寫前】相比意思變錯了（最重要）、用了沒有解釋的詞、指代不明、跳了步驟、句子不通順、前後矛盾、數字對不上。只列嚴重的，最多 5 句；普通的句子不要挑剔。每句一行：「句｜照抄原句（20–60 字）｜哪裡看不懂」。沒有就寫「句｜無」。\n二、答小測，每題一行：「題號 答案字母」。\n\n=== 故事 ===\n'+fb+('\n\n=== 改寫前（只用來核對意思，文字本來就不通順） ===\n'+json.dumps({k:v for k,v in src.items() if k not in('quiz','Q')},ensure_ascii=False) if src else '')+'\n\n=== 講義（要檢查的是這一份） ===\n'+json.dumps(body,ensure_ascii=False)+'\n\n=== 小測 ===\n'+'\n'.join(T),RM)
    iss=[l.split('｜',1)[1] for l in t.split('\n') if l.strip().startswith('句｜') and '無' != l.split('｜')[1].strip()]
    got={int(m[1]):m[2] for m in re.finditer(r'^\W*(\d)\s*[.、:： ]*\s*([ABC])\b',t,re.M)}
    if os.environ.get('FIX') and iss:
        a={k:v for k,v in n.items() if k in src};a,c=plain.repair(src,a,iss);n.update(a);json.dump(n,open(f'{D}/{i}.json','w'),ensure_ascii=False,indent=1);iss.append(f'→ 已改 {c} 個區塊')
    return i,iss,[(j+1,k,got.get(j+1)) for j,k in enumerate(K) if got.get(j+1)!=k]
if __name__=='__main__':
    n=0;R={}
    with ThreadPoolExecutor(6) as ex:
        for f in as_completed([ex.submit(one,i) for i in ids]):
            i,a,b=f.result();n+=len(a);R[i]=(a,b);print(i,'｜看不懂',len(a),'｜答錯',b,flush=True);[print('   ',x,flush=True) for x in a]
    print('合共',n,'句；',len(ids),'堂');json.dump(R,open(D+'/../reader.out','w'),ensure_ascii=False)
