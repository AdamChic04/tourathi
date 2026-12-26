import time,json,urllib.request,urllib.parse,concurrent.futures as cf,re
UA={'User-Agent':'heritage-ar-research/1.0'}
def j(u):
    for t in range(4):
        time.sleep(3.5)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25))
        except Exception as e: err=str(e); time.sleep(12 if '429' in err else 1)
    return {'err':err}
have={m['title'] for m in json.load(open('../ub/meta.json',encoding='utf8'))}
C='https://commons.wikimedia.org/w/api.php?format=json&action=query&'
qs=[C+'list=geosearch&gsnamespace=6&gslimit=500&gsradius=700&gscoord=32.3275|36.3685']+[C+'list=search&srnamespace=6&srlimit=100&srsearch='+urllib.parse.quote(q) for q in ('Umm el-Jimal church','Umm al-Jimal west church','Umm Qais -Jimal arches basalt church Jordan','"Umm el Jimal"','"Um el Jimal"','"Umm Al Jimal"','"Umm el-Jemal"','أم الجمال كنيسة','"أم الجمال"','"Um Al Jimal"','"Umm al-Jamal"')]
ov=['https://api.openverse.org/v1/images/?page_size=20&page=%d&q=%s'%(p,urllib.parse.quote(q)) for q in ('Umm el-Jimal','Umm al-Jimal','Um el Jimal','Umm al Jimal church','Umm Al Jimal Jordan','Um Al Jimal') for p in (1,2)]
with cf.ThreadPoolExecutor(2) as ex:
    a=ex.submit(lambda:[j(u) for u in qs]); b=ex.submit(lambda:[j(u) for u in ov]); R=a.result(); O=b.result()
new=set()
for r in R:
    q=r.get('query',{}); 
    if 'err' in r: print(r['err'])
    for x in q.get('geosearch',[])+q.get('search',[]): 
        if x['title'] not in have: new.add(x['title'])
print(len(new)); print('\n'.join(sorted(new)))
seen={}
for r in O:
    if 'err' in r: print(r['err'])
    for x in r.get('results',[]): seen[x['id']]=x
print(len(seen))
for x in seen.values(): print(x['source'],x['license'],x['license_version'],'|',x['title'],'|',x['creator'],'|',x['foreign_landing_url'],x.get('width'))
json.dump(list(seen.values()),open('ov.json','w'))
