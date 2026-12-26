import json,urllib.request,urllib.parse,sys,time,re,os,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf8'); H={'User-Agent':'heritage-ar-research/1.0'}
P=json.load(open('qb/list.json',encoding='utf8')); meta=[]; old=json.load(open('qb/meta.json',encoding='utf8')); ls=sorted(P)
had=json.load(open('qb/had.json',encoding='utf8'))
def ask(u):
    for t in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: return None
            time.sleep(6)
def one(a):
    k,x=a; i=x['imageinfo'][0]; m=i['extmetadata']; lic=m.get('LicenseShortName',{}).get('value','')
    if i['width']<900 or not re.match(r'CC|Public|PD|No rest',lic) or not x['title'].lower().endswith(('.jpg','.jpeg','.png','.webp')): return None
    f=f'qb/ph/{k:03d}.jpg'
    if not os.path.exists(f):
        d=ask(i.get('thumburl') or i['url'])
        if not d: return None
        open(f,'wb').write(d); time.sleep(.35)
    e={d['name']:d['value'] for d in (i.get('metadata') or []) if d['name'] in('FocalLength','FocalLengthIn35mmFilm','Model','DateTimeOriginal','GPSLatitude','GPSLongitude')}
    return dict(k=k,title=x['title'],w=i['width'],h=i['height'],lic=lic,author=re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')).strip(),exif=e,url=i['descriptionurl'])
with ThreadPoolExecutor(3) as T: meta=[m for m in T.map(one,enumerate([P[t] for t in ls if t not in had],100)) if m]
new=meta; meta=[m for m in old if m['k']<100]+meta
json.dump(meta,open('qb/meta.json','w',encoding='utf8'),ensure_ascii=False,indent=0); print('kept',len(meta),'authors',len({m['author'] for m in meta}))
for m in new: print(m['k'],m['title'][5:70],m['w'],m['h'],m['lic'],m['author'][:22],m['exif'].get('FocalLengthIn35mmFilm'),m['exif'].get('FocalLength'),(m['exif'].get('Model') or '')[:16])
T=[]
for m in new:
    im=cv2.imread(f"qb/ph/{m['k']:03d}.jpg"); s=min(190/im.shape[1],190/im.shape[0]); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c=np.zeros((195,195,3),np.uint8); c[:im.shape[0],:im.shape[1]]=im; cv2.putText(c,str(m['k']),(3,20),0,.7,(0,255,255),2); T.append(c)
while len(T)%10: T.append(T[0]*0)
cv2.imwrite('qb/sheet2.jpg',np.vstack([np.hstack(T[i:i+10]) for i in range(0,len(T),10)]))
