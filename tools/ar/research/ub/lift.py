import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../ar/py'); sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import numpy as np,cv2,pickle,time,os
from multiprocessing import Pool
from scipy.spatial import cKDTree
from cm import CM
import build_mafraq_umm_al_jimal_barracks as B
DY=1.33
# standing walls: axis, value, range along the wall, height that stands along it
f=lambda s:(lambda u:np.interp(u,*zip(*s)))
c_=lambda v:(lambda u:np.full(len(u),v))
W=[(2,0.,(-27.7,-23.4),c_(13.0)),(2,0.,(-23.35,-13.3),f(B.EAST_SOUTH)),(2,.12,(-.2,27.7),f(B.EAST_NORTH)),(0,-27.75,(-33,-.05),lambda z:np.where(z>-4.4,13.0,f(B.SOUTH)(-z))),(2,19.,(-13.1,-.3),f(B.CHAPEL_EAST)),
   (0,-13.2,(.2,18.9),f(B.CHAPEL_SOUTH)),(0,-.25,(.2,18.9),c_(4.7)),(0,-23.35,(-4.3,-.05),c_(13.0)),(2,-24.05,(-1.3,4.8),f(B.BLOCK_FRONT))]
def plane(c,d):
    t=np.full(len(d),np.inf)
    for ax,v,a,top in W:
        with np.errstate(all='ignore'): s=(v-c[ax])/d[:,ax]
        X=c+d*s[:,None]; u=X[:,2-ax]; lo=1.0 if a[0]<-13 or ax==0 else .5 if v<18 else 1.0
        if v==-24.05: lo=3.7
        with np.errstate(all='ignore'): hit=(s>0)&(u>a[0])&(u<a[1])&(X[:,1]>lo)&(X[:,1]<top(np.nan_to_num(u))-.15)&(s<t)
        t[hit]=s[hit]
    return np.where(np.isfinite(t),t,np.nan)
def job(a):
    from rec import detect
    k,r,(w0,h0),uv,Z,side=a; cv2.setNumThreads(1); p=f'hi/{k:03d}.jpg'; p=p if os.path.exists(p) else f'ph/{k:03d}.jpg'; im=cv2.imread(p,0); s=side/max(im.shape); g=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); u,D=detect(g); s=side/max(w0,h0); S=max(w0,h0)
    c=-cv2.Rodrigues(r[:3])[0].T@r[3:6]-[0,DY,0]; K=np.array([[r[6]*S*s,0,w0*s/2],[0,r[6]*S*s,(h0/2+r[8]*S)*s],[0,0,1.]]); n=cv2.undistortPoints(u.reshape(-1,1,2),K,np.array([r[7],0,0,0.]))[:,0].astype(float); d=np.c_[n,np.ones(len(n))]@cv2.Rodrigues(r[:3])[0]
    T=cKDTree(uv*s); dd,ii=T.query(u,k=5,distance_upper_bound=16); t=np.full(len(d),np.nan); q=np.zeros(len(d),int); pl=plane(c,d)
    for i in range(len(d)):
        h=ii[i][np.isfinite(dd[i])]; m=np.median(Z[h]) if len(h) else np.nan
        if len(h) and dd[i][0]<1.6: t[i]=Z[h[0]]; q[i]=3
        elif np.isfinite(pl[i]) and (len(h)==0 or abs(m-pl[i])<.02*pl[i]+.3): t[i]=pl[i]; q[i]=2
        elif len(h)>=3 and np.ptp(Z[h])<.02*m: z=1/(dd[i][:len(h)]+1); t[i]=(Z[h]*z).sum()/z.sum(); q[i]=1
    X=c+d*t[:,None]; ok=np.isfinite(t)&(np.abs(X[:,0])<29)&(X[:,1]>.3)&(X[:,1]<14.2)&(X[:,2]>-34.5)&(X[:,2]<20)
    return k,dict(X=X[ok],D=D[ok].astype(np.uint8),v=q[ok],cam=c)
if __name__=='__main__':
    t=time.time(); M=CM(); J=[]
    for k in M.C:
        uv=np.array([M.TR[i][k] for i in M.Y if k in M.TR[i]]); X=np.array([M.Y[i] for i in M.Y if k in M.TR[i]]); u,z=M.proj(k,X); ok=np.linalg.norm(u-uv,axis=1)<4*max(M.SZ[k])/1600; J.append((k,M.C[k],M.SZ[k],uv[ok],z[ok]))
    L={}
    with Pool(5) as Q:
        for k,v in Q.map(job,[j+(sd,) for j in J for sd in (1100,640)],chunksize=1): L[k]={**L[k],**{q:np.concatenate([L[k][q],v[q]]) for q in 'XDv'}} if k in L else v
    pickle.dump(L,open('lift2.pkl','wb')); print({k:(len(v['X']),int((v['v']==3).sum())) for k,v in sorted(L.items())},round(time.time()-t),'s')
