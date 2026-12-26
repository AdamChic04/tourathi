"""python -X utf8 behind.py [ids]   m2 of back sides really in sight in the worst picture (each pixel counted by its own size), and where"""
import json,sys,math
import numpy as np, mesh_check as M
from concurrent.futures import ProcessPoolExecutor
P='C:/Users/ahmad/StudioProjects/tourathi'
def one(a):
    e,shots=a; v,n,c,f=M.read_glb(f"{P}/assets/ar/{e['id']}/model.glb")[0]; al=c[f[:,0],3]; f=f[al>=30]
    q=v[c[:,3]>=80]; lo,hi=q.min(0),q.max(0); V,_=M.places(e,lo,hi,shots); mid,D=(lo+hi)/2,float(np.linalg.norm(hi-lo))
    t=v[f]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; C=t.mean(1); ok=c[f[:,0],3]>=80
    eyes=[V[0],V[3],V[5]]+[(mid+np.array([math.sin(r),(.1,.45,.9)[i%3],math.cos(r)])*D*.75,mid,50) for i in range(12) for r in [math.radians(i*30+8)]]
    worst=(0,None,0)
    for eye,to,fov in eyes:
        cam=M.Camera(eye,to,fov,(900,640)); d,i,b,_=M.draw(cam,v,f); h=(i>=0)&b; h&=ok[np.where(i>=0,i,0)]
        if not h.any(): continue
        k=i[h]; ray=C[k]-np.asarray(eye,float); r=np.linalg.norm(ray,axis=1); s=np.abs((ray*N[k]).sum(1))/r; w=(d[h]/cam.k)**2/np.maximum(s,.15)
        if w.sum()>worst[0]:
            tot=np.zeros(len(f)); np.add.at(tot,k,w); j=np.argsort(-tot)[:3]; mark=(h,d,i,k,eye,to); worst=(w.sum(),[(np.round(C[x],1).tolist(),round(float(tot[x]),2),c[f[x,0]].tolist()) for x in j],int(h.sum()))
    if worst[1]:
        import cv2
        h,d,i,k,eye,to=mark; h=h.reshape(640,900); i=i.reshape(640,900); img=np.zeros((*h.shape,3),'u1'); g=i>=0; L=np.abs(N@np.array([.4,.75,.53]))*.6+.4
        img[g]=(c[f[i[g],0],2::-1]*L[i[g]][:,None]); img[h]=(0,0,255)
        ys,xs=np.where(h); y,x=int(np.median(ys)),int(np.median(xs)); y0,x0=max(0,min(y-110,h.shape[0]-220)),max(0,min(x-150,h.shape[1]-300)); z=cv2.resize(img[y0:y0+220,x0:x0+300],(873,640),interpolation=cv2.INTER_NEAREST)
        cv2.imwrite(f"../match/behind_{e['id']}.png",np.hstack([img,z])); print(e['id'],'eye',np.round(eye,1).tolist(),'to',np.round(to,1).tolist())
    return e['id'],round(float(worst[0]),2),worst[2],worst[1]
if __name__=='__main__':
    ids=sys.argv[1:]; items=[e for e in json.load(open(P+'/assets/ar/catalog.json',encoding='utf8'))['experiences'] if not ids or e['id'] in ids]; s=json.load(open(P+'/tools/ar/gallery_views.json',encoding='utf8'))
    with ProcessPoolExecutor(5) as p:
        for r in p.map(one,[(e,s) for e in items]): print(r[0].ljust(40),r[1],'m2',r[2],'px',r[3]); sys.stdout.flush()
