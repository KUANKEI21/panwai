#!/usr/bin/env python3
# 檢查改寫稿：chk.py <src 資料夾> <草稿資料夾> <id…>；通過才算完成
import json,sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
a=sys.argv[1:];sys.argv=['x'];import plain
for i in a[2:]:
    try:
        s=json.load(open(f'{a[0]}/{i}.json'))['src'];n=json.load(open(f'{a[1]}/{i}.json'));g,F=plain.check(s,{k:n.get(k) for k in s})
        if any('<' in x for x in plain.strs(n)) and i in plain.APPS:g=g+['應用課不可有 < 符號']
        if i in plain.APPS and any(c in x for x in plain.strs(n) for c in'|>\n'):g=g+['應用課不可有 | > 或換行']
    except Exception as e:g,F=[repr(e)[:200]],{}
    print(i,'通過' if not g and not F else json.dumps([g,F],ensure_ascii=False))
