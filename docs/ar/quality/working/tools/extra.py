# shadow map texel now and when fitted to the building only; canvas of the simulation; cost per frame
import json,math,numpy as np
from pathlib import Path
from perf import CAT,A,box,Q
import struct
S={s['id']:s['site'] for s in json.loads((Q/'base/assets/ar_demo/sites.json').read_text(encoding='utf8'))}
d=json.load(open('perf.json'));out={}
for e in CAT:
    i=e['id'];g=A/i/e['model']['file'];b=g.read_bytes();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);m=j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['POSITION']];lo,hi=box(g)
    sun=np.array([.3,.7,.65]);z=sun/np.linalg.norm(sun);x=np.cross([0,1,0],z);x/=np.linalg.norm(x);y=np.cross(z,x)
    def texel(a,c): 
        q=np.array([[ (c if k>>t&1 else a)[t] for t in range(3)] for k in range(8)]);return max(np.ptp(q@x)+2,np.ptp(q@y)+2)/2048*100
    v=d[i];L=v['lods'];l=L[0];gr=sum(c for q,c in v['evidence'].items() if int(q)<51);w=v['views'][1]
    now=4*l['tris'] if v['evidence'].get('255') is not None and i!='petra-treasury' else l['tris'];new=(3*gr+2*(l['tris']-gr)) if i!='petra-treasury' else l['tris']
    s=S.get(i);c=None
    if s: h=round(1.5*(s['height']+s['sky']));dpr=1080/412;res=min(1.5,max(1280*0+s['scale']*max(1,915/826)*dpr,.5));c=dict(h=h,mp=1920*h/1e6,res=round(res,2),mpNew=1280*res*(s['height']+s['sky'])*res/1e6)
    out[i]=dict(texelNow=texel([m['min'][0],0,m['min'][2]],m['max']),texelNew=texel([lo[0],max(0,lo[1]),lo[2]],hi),trisFrameNow=now,trisFrameNew=new,vertsPerSecNow=now*l['before']['acmr16']*60,vertsPerSecNew=new*l['afterPack']['acmr16']*30,canvas=c)
json.dump(out,open('extra.json','w'),indent=1)
for k,o in out.items(): print(k[:28].ljust(28),f"{o['texelNow']:.1f} {o['texelNew']:.1f} cm | {o['trisFrameNow']} {o['trisFrameNew']} | {o['vertsPerSecNow']/1e6:.1f} {o['vertsPerSecNew']/1e6:.1f} Mv/s |",o['canvas'])
