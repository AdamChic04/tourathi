import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../ar/py')
import numpy as np,cv2,pickle,time
from multiprocessing import Pool
from scipy.spatial import cKDTree
FL=9.45
def cams():
    from meas import M
    m=M(); C={}
    for k,i in m.I.items():
        f,cx,cy,r=i.camera.params; W=i.cam_from_world().matrix(); C[k]=dict(f=f,cx=cx,cy=cy,r=r,R=W[:,:3]@m.A.T,c=m.cam(k)+[0,FL,0],w=i.camera.width,h=i.camera.height)
    return C
# standing flat walls: axis, value, ranges of the other two axes (order x,y,z)
W=[(2,-9.55,(-12.4,-2.6),(.8,15.0)),(2,-9.55,(2.6,12.4),(.8,14.6)),(0,-13.95,(-27.5,-1.9),(1.2,12.2)),(2,0.0,(-13.9,-12.45),(-.4,12.0)),(2,0.05,(12.35,13.85),(4.2,11.5)),(0,-12.6,(-9.4,-.3),(.8,12.0)),(0,12.6,(-9.4,-.3),(.8,11.6))]
def plane(c,d):
    t=np.full(len(d),np.inf); ok=np.zeros(len(d),bool)
    for ax,v,a,b in W:
        with np.errstate(all='ignore'): s=(v-c[ax])/d[:,ax]
        X=c+d*s[:,None]; u=X[:,2-ax]; hit=(s>0)&(u>a[0])&(u<a[1])&(X[:,1]>b[0])&(X[:,1]<b[1])&(s<t); t[hit]=s[hit]; ok|=hit
    return np.where(ok,t,np.nan)
def job(a):
    from rec import detect
    k,c,uv,Z,side=a; cv2.setNumThreads(1); im=cv2.imread(f'ph1/{k:03d}.jpg',0); s=min(1.,side/max(im.shape)); g=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); u,D=detect(g)
    K=np.array([[c['f']*s,0,c['cx']*s],[0,c['f']*s,c['cy']*s],[0,0,1.]]); n=cv2.undistortPoints(u.reshape(-1,1,2),K,np.array([c['r'],0,0,0.]))[:,0].astype(float); d=np.c_[n,np.ones(len(n))]@c['R']
    T=cKDTree(uv*s); dd,ii=T.query(u,k=5,distance_upper_bound=18); t=np.full(len(d),np.nan); q=np.zeros(len(d),int); pl=plane(c['c'],d)
    for i in range(len(d)):
        h=ii[i][np.isfinite(dd[i])]; m=np.median(Z[h]) if len(h) else np.nan
        if len(h) and dd[i][0]<2.2: t[i]=Z[h[0]]; q[i]=3
        elif np.isfinite(pl[i]) and (len(h)==0 or abs(m-pl[i])<.5): t[i]=pl[i]; q[i]=2      # on a flat wall and nothing in front of it
        elif len(h)>=3 and np.ptp(Z[h])<.02*m: w=1/(dd[i][:len(h)]+1); t[i]=(Z[h]*w).sum()/w.sum(); q[i]=1
    X=c['c']+d*t[:,None]; ok=np.isfinite(t)&(np.abs(X[:,0])<17)&(X[:,1]>-1.6)&(X[:,1]<19)&(X[:,2]>-30)&(X[:,2]<2)
    return k,dict(X=X[ok],D=D[ok].astype(np.uint8),v=q[ok],cam=c['c'])
if __name__=='__main__':
    from meas import M
    t=time.time(); C=cams(); m=M(); J=[]
    for k,i in m.I.items():
        uv=[];X=[]
        for p in i.points2D:
            if p.has_point3D():
                P=m.R.points3D[p.point3D_id]
                if P.track.length()>=3 and P.error<1.6: uv.append(p.xy); X.append(P.xyz)
        if len(uv)>=30: Y=m.to(np.array(X))+[0,FL,0]; J.append((k,C[k],np.array(uv),(Y-C[k]['c'])@C[k]['R'][2]))
    pickle.dump(C,open('allcams.pkl','wb'))
    L={}
    with Pool(6) as Q:
        for k,v in Q.map(job,[j+(sd,) for j in J for sd in (1100,640)],chunksize=2):
            if k in L: L[k]={**L[k],**{q:np.concatenate([L[k][q],v[q]]) for q in 'XDv'}}
            else: L[k]=v
    L={k:v for k,v in L.items() if len(v['X'])>=40}; pickle.dump(L,open('lift2.pkl','wb')); print(len(L),{k:(len(v['X']),int((v['v']==2).sum()),round(float(np.degrees(np.arctan2(v['cam'][0],v['cam'][2]+8))))) for k,v in sorted(L.items())},round(time.time()-t),'s')
