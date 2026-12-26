"""petra_commons.py <prefix> <category or search> [count] : lists files and downloads 1280 px thumbs politely"""
import sys,json,urllib.request,urllib.parse,time,os
H={'User-Agent':'heritage-ar-research/1.0'}
def api(**k):
    k.update(format='json'); u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k)
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40))
pre,q,n=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 20
ex=dict(prop='imageinfo',iiprop='url|extmetadata|size|timestamp',iiurlwidth=1280)
if q.startswith('Category:'): r=api(action='query',generator='categorymembers',gcmtitle=q,gcmtype='file',gcmlimit=n,**ex)
else: r=api(action='query',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=n,**ex)
P=list(r.get('query',{}).get('pages',{}).values()); L=[]
for i,p in enumerate(P):
    I=p.get('imageinfo',[{}])[0]; m=I.get('extmetadata',{}); L.append(dict(i=i,title=p['title'],url=I['url'],thumb=I.get('thumburl'),lic=m.get('LicenseShortName',{}).get('value'),w=I['width'],h=I['height']))
    f=f'{pre}_{i}.jpg'
    if len(sys.argv)>4: 
        for t in range(3):
            try: open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(L[-1]['thumb'].replace('/1280px','/500px') if sys.argv[4]=='s' else L[-1]['thumb'],headers=H),timeout=40).read()); break
            except Exception as e: time.sleep(6)
        time.sleep(.6)
    print(i,p['title'],L[-1]['lic'],I['width'],I['height'])
json.dump(L,open(pre+'.json','w'))
