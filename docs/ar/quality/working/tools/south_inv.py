"""which triangles are only seen from behind, and from which eye"""
import json,sys,math,numpy as np, mesh_check as M
P='C:/Users/ahmad/StudioProjects/tourathi'
e=next(x for x in json.load(open(P+'/assets/ar/catalog.json',encoding='utf8'))['experiences'] if x['id']==sys.argv[1]); s=json.load(open(P+'/tools/ar/gallery_views.json',encoding='utf8'))
v,n,c,f=M.read_glb(f"{P}/assets/ar/{e['id']}/model.glb")[0]; f=f[c[f[:,0],3]>=30]; q=v[c[:,3]>=80]; lo,hi=q.min(0),q.max(0); V,_=M.places(e,lo,hi,s); mid,D=(lo+hi)/2,float(np.linalg.norm(hi-lo))
eyes=[(V[0],0),(V[3],0),(V[5],0)]
for i in range(12):
    t=math.radians(i*30+8); eyes.append(((mid+np.array([math.sin(t),(.1,.45,.9)[i%3],math.cos(t)])*D*.75,mid,50),1))
F=np.zeros((15,len(f))); B=np.zeros((15,len(f)))
for j,((eye,t,fov),g) in enumerate(eyes):
    d,i,b,_=M.draw(M.Camera(eye,t,fov,(700,500)),v,f); h=i>=0; np.add.at(F[j],i[h&~b],1); np.add.at(B[j],i[h&b],1)
t=v[f]; nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(nn,axis=1)/2; bad=(B.sum(0)>3)&(F.sum(0)<.05*B.sum(0))&(c[f[:,0],3]>=80)
for j,(x,g) in enumerate(eyes):
    m=bad&(B[j]>3)
    if m.any(): print('eye',j,np.round(x[0],1),'->',np.round(x[1],1),'area',round(ar[m].sum(),1))
for k in np.argsort(-ar*bad)[:14]:
    if bad[k]: print(np.round(t[k],2).tolist(),'n',np.round(nn[k]/2/ar[k],1).tolist(),c[f[k,0]].tolist(),'eyes',np.nonzero(B[:,k]>0)[0].tolist())
