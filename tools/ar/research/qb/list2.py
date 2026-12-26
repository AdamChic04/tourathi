import json,urllib.request,urllib.parse,sys,time,re
sys.stdout.reconfigure(encoding='utf8'); H={'User-Agent':'heritage-ar-research/1.0'}
def ask(**k):
    k.update(action='query',format='json')
    for t in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k),headers=H),timeout=25))
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(8)
P={}
def add(tag,**k):
    c={}; n=0
    while True:
        r=ask(prop='imageinfo',iilimit=1,iiprop='extmetadata|size|url|metadata',iiurlwidth=1600,**k,**c)
        for v in r.get('query',{}).get('pages',{}).values():
            if 'imageinfo' in v: P.setdefault(v['title'],v); n+=1
        c=r.get('continue') or {}
        if not c or n>300: break
    print(tag,n,len(P),flush=True)
P=json.load(open('qb/list.json',encoding='utf8'))
for q in ['Qasr al-Bint','Qasr el-Bint','Kasr al-Bint','Qasr al-Bint Firaun','Temple of Dushara Petra','Petra temple Qasr Bint']:
    r=ask(list='search',srsearch=q,srnamespace=6,srlimit=50); t=[x['title'] for x in r.get('query',{}).get('search',[])]; print(q,len(t),r.get('error',''))
    t=[x for x in t if x not in P and x.lower().endswith(('.jpg','.jpeg','.png'))]
    if t: add(q,titles='|'.join(t))
json.dump(P,open('qb/list.json','w',encoding='utf8'),ensure_ascii=False)
