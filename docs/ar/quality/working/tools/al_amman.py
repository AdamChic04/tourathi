import json,sys
d=json.load(open(sys.argv[1],encoding='utf8'))
for i in sys.argv[2:]:
    print('#####',i); print(json.dumps(d['monuments'].get(i),ensure_ascii=False,indent=0))
print('SHARED',json.dumps([{k:v for k,v in x.items() if k!='ids'} for x in d.get('shared',[])],ensure_ascii=False,indent=0)[:5000])
