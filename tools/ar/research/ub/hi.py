import json,urllib.request,time,os,sys
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('list.json',encoding='utf8')); L=[x for x in sorted(P.values(),key=lambda x:x['title'])]
def one(k):
    i=L[k]['imageinfo'][0]; f=f'hi/{k:03d}.jpg'
    if os.path.exists(f): return
    u=i['url'] if i['width']<=4100 and i['height']<=4100 else i['thumburl'].replace('/1600px-','/3840px-').replace('/1920px-','/3840px-')
    for t in range(4):
        try: d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'heritage-ar-research/1.0'}),timeout=40).read(); open(f,'wb').write(d); print(k,len(d),flush=True); time.sleep(.3); return
        except Exception as e: print(k,e,flush=True); time.sleep(4)
with ThreadPoolExecutor(3) as T: list(T.map(one,map(int,sys.argv[1:])))
