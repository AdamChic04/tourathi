import json,glob,sys
ids=sys.argv[1:]
for f in ['history1','history2','history3','geometry','alignment','visual','experience','performance','tracking']:
    try: d=json.load(open(f'C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/qa/find/{f}.json',encoding='utf8'))
    except Exception as e: print('--',f,'missing'); continue
    m=d['monuments']
    for i in ids:
        e=[x for x in m if x.get('id')==i] if isinstance(m,list) else ([m[i]] if i in m else [])
        for x in e: print(f'\n##### {f} {i}'); print(json.dumps(x,ensure_ascii=False,indent=0) if f not in('performance','tracking') else json.dumps(x,ensure_ascii=False)[:5000])
