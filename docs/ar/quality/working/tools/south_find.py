import json,glob,sys
ids=sys.argv[1:]
for i in ids:
    print('#####',i)
    for f in sorted(glob.glob('find/*.json')):
        d=json.load(open(f,encoding='utf8'))
        if 'palette' in f: continue
        m=d.get('monuments',{}).get(i)
        if not m: print('--',f,'none'); continue
        print('==',f,m.get('score'),m.get('why'))
        for p in m.get('problems',[]):
            print('  *',p.get('severity'),'|',p.get('what'),'\n     EV',p.get('evidence'),'\n     FIX',p.get('fix'),'\n     SRC',p.get('source'))
