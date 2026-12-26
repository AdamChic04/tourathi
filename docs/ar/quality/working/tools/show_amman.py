import json,sys,glob
ids=sys.argv[1:]
for f in sorted(glob.glob('*.json')):
    if f=='palette.json': continue
    d=json.load(open(f,encoding='utf8'))
    for i in ids:
        m=d['monuments'].get(i) if isinstance(d['monuments'],dict) else [x for x in d['monuments'] if x.get('id')==i]
        if m: print('#####',f,i); print(json.dumps(m,ensure_ascii=False,indent=0))
