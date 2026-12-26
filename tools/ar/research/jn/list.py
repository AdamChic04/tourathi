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
r=ask(list='search',srsearch='Nymphaeum Jerash',srnamespace=14,srlimit=30); print([x['title'] for x in r['query']['search']])
for c in ['Category:Nymphaeum (Jerash)','Category:Nymphaeum of Jerash','Category:Nymphaeum, Jerash','Category:Jerash Nymphaeum','Category:Nymphaeum of Gerasa']: add(c,generator='categorymembers',gcmtitle=c,gcmlimit=50,gcmtype='file')
for q in ['Nymphaeum Jerash','Nymphaeum Gerasa','Nymphäum Gerasa Jerash','Nymphée Jerash','Ninfeo Jerash Gerasa','Ninfeo Gerasa','Jerash fountain Roman cardo nymph']: add(q,generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=50)
json.dump(P,open('jn/list.json','w',encoding='utf8'),ensure_ascii=False)
