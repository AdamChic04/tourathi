"""geo_seen.py <id> "ex,ey,ez>tx,ty,tz" [fov] [p=x,y ...]: which surfaces show their back there, and what lies under given pixels."""
import sys,numpy as np,mesh_check as M,os
i,view,*rest=sys.argv[1:]; e,t=[[float(k) for k in s.split(',')] for s in view.split('>')]; fov=60; px=[]
for r in rest:
    if r.startswith('p='): px.append([int(k) for k in r[2:].split(',')])
    else: fov=float(r)
v,n,c,f=M.read_glb(f"{M.HERE}/../base/assets/ar/{i}/model.glb")[0]; f=f[c[f[:,0],3]>=30]; cam=M.Camera(e,t,fov,(900,600))
d,g,b,_=M.draw(cam,v,f); hit=np.where(g>=0)[0]; P=np.zeros((len(d),3)); P[hit]=cam.e+(cam.rays(hit)*d[hit][:,None])@cam.r
T=v[f]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
k=np.where(b&(g>=0))[0]; print('back-facing pixels',len(k),'of',len(hit))
if len(k):
    key=np.c_[np.round(P[k]/2),np.round(N[g[k]]*2)].astype(int); u,inv,m=np.unique(key,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(-1)
    for j in np.argsort(-m)[:10]:
        s=k[inv==j]; print(m[j],'at',np.round(P[s].mean(0),2),'normal',np.round(N[g[s]].mean(0),1),'colour',c[f[g[s[0]],0]].tolist(),'pixel',s[0]%900,s[0]//900)
for x,y in px:
    s=y*900+x; print((x,y),'point',np.round(P[s],2) if g[s]>=0 else 'nothing', '' if g[s]<0 else (np.round(N[g[s]],2).tolist(),c[f[g[s],0]].tolist(),'triangle',np.round(T[g[s]],2).tolist(),'back' if b[s] else 'front'))
