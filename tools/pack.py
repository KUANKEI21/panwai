#!/usr/bin/env python3
# 人手／subagent 寫的教案文字 → content/core/<id>.json。pack.py <id> <文字檔>；有問題會列出，不寫檔
import sys,json
i,f=sys.argv[1:3];sys.argv=['x'];sys.path.insert(0,__file__.rsplit('/',1)[0]);import core
d={k:core.FB[i][k] for k in('q','fable','point')};a,_,b=open(f).read().partition('=====')
e=core.p2(a,d)+core.p3(b,d)
if e:print('未通過：\n'+'\n'.join(e));sys.exit(1)
json.dump(d,open(core.OUT+i+'.json','w'),ensure_ascii=False,indent=1);print('通過，已寫入',i)
