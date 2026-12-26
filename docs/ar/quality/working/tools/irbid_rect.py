"""irbid_rect.py <id> "ox,oz" "dx,dz" u0 u1 y0 y1 pxperm out [gridstep]: photo laid flat on an upright plane; u runs along (dx,dz) from (ox,oz)"""
import sys,json,numpy as np
from PIL import Image,ImageDraw
i,o,d=sys.argv[1],*[np.array(list(map(float,s.split(',')))) for s in sys.argv[2:4]];u0,u1,y0,y1,s=map(float,sys.argv[4:9])
B='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/';p=json.load(open(B+f'poses/{i}.json'));im=np.asarray(Image.open(B+p['photo']).convert('RGB'));k=im.shape[1]/1280
d=d/np.linalg.norm(d);M=np.array(p['view']).reshape(4,4).T
U,Y=np.meshgrid(np.arange(u0,u1,1/s),np.arange(y1,y0,-1/s));w=np.stack([o[0]+d[0]*U,Y,o[1]+d[1]*U,np.ones_like(U)],-1)@M.T
a=((640-w[...,0]/w[...,2]*p['focal'])*k).astype(int);b=((p['height']/2+w[...,1]/w[...,2]*p['focal'])*k).astype(int);ok=(a>=0)&(b>=0)&(a<im.shape[1])&(b<im.shape[0])&(w[...,2]<0)
q=np.zeros((*U.shape,3),np.uint8);q[ok]=im[b[ok],a[ok]];q=Image.fromarray(q);D=ImageDraw.Draw(q);g=float(sys.argv[10]) if len(sys.argv)>10 else 1
for v in np.arange(np.ceil(u0/g)*g,u1,g): D.line([((v-u0)*s,0),((v-u0)*s,q.height)],fill=(255,0,0));D.text(((v-u0)*s+2,2),f'{v:.1f}',fill=(255,255,0))
for v in np.arange(np.ceil(y0/g)*g,y1,g): D.line([(0,(y1-v)*s),(q.width,(y1-v)*s)],fill=(255,0,0));D.text((2,(y1-v)*s+2),f'{v:.1f}',fill=(255,255,0))
q.save(sys.argv[9])
