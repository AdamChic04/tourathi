"""irbid_who.py <id>: which camera sees which surface from behind"""
import json,sys,math,numpy as np
import mesh_check as M
P='C:/Users/ahmad/StudioProjects/tourathi'
e=next(x for x in json.load(open(P+'/assets/ar/catalog.json',encoding='utf8'))['experiences'] if x['id']==sys.argv[1]); shots=json.load(open(P+'/tools/ar/gallery_views.json',encoding='utf8'))
v,n,c,f=M.read_glb(f"{P}/assets/ar/{e['id']}/model.glb")[0]; k=c[f[:,0],3]>=30; f=f[k]; q=v[c[:,3]>=80]; lo,hi=q.min(0),q.max(0); V,_=M.places(e,lo,hi,shots); mid,D=(lo+hi)/2,float(np.linalg.norm(hi-lo))
eyes=[V[0],V[3],V[5]]+[(mid+np.array([math.sin(math.radians(i*30+8)),(.1,.45,.9)[i%3],math.cos(math.radians(i*30+8))])*D*.75,mid,50) for i in range(12)]
F=np.zeros(len(f));B=np.zeros((15,len(f)))
for j,(eye,t,fov) in enumerate(eyes):
    cam=M.Camera(eye,t,fov,(700,500)); d,i,b,_=M.draw(cam,v,f); h=i>=0; np.add.at(F,i[h&~b],1); np.add.at(B[j],i[h&b],1)
t=v[f]; area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2; s=B.sum(0); bad=np.where((s>3)&(F<.05*s)&(c[f[:,0],3]>=80))[0]
for j in range(15):
    b=[x for x in bad if B[j][x]>0]
    if b: b.sort(key=lambda x:-B[j][x]); print(j,np.round(eyes[j][0],1).tolist(),'->',np.round(eyes[j][1],1).tolist(),round(float(area[b].sum()),1),'m2',[(t[x].mean(0).round(1).tolist(),int(B[j][x])) for x in b[:4]])
