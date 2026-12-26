# App-style SIFT points with 3D positions, from photos whose cameras are solved
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../ar/py')
import numpy as np,cv2,json,pickle,time
from multiprocessing import Pool
S=1.445; FL=-.04
def cams():
    from meas import M
    m=M(); C={}
    for k,i in m.I.items():
        f,cx,cy,r=i.camera.params; W=i.cam_from_world().matrix(); R=W[:,:3]@m.A.T; c=(m.cam(k)+[0,FL,0])*S; C[k]=dict(f=f,cx=cx,cy=cy,r=r,R=R,c=c,w=i.camera.width,h=i.camera.height)
    return C
def feats(a):
    from rec import detect
    k,c,side=a; cv2.setNumThreads(1); im=cv2.imread(f'ph/{k:03d}.jpg',0); s=side/max(im.shape); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); u,d=detect(im)
    K=np.array([[c['f']*s,0,c['cx']*s],[0,c['f']*s,c['cy']*s],[0,0,1.]]); n=cv2.undistortPoints(u.reshape(-1,1,2),K,np.array([c['r'],0,0,0.]))[:,0]; return k,dict(u=u,d=d.astype(np.float32),n=n.astype(np.float64),f=c['f']*s)
def lift(a):
    k,F,C,near=a; cv2.setNumThreads(1); A=F[k]; ca=C[k]; ray=lambda q,n:(np.c_[n,np.ones(len(n))]@q['R']); E=[[] for _ in A['n']]
    m=cv2.BFMatcher()
    for j in near:
        B=F[j]; cb=C[j]; g=[x for x in m.knnMatch(A['d'],B['d'],k=2) if x[0].distance<.82*x[1].distance]
        if len(g)<15: continue
        ia=np.array([x[0].queryIdx for x in g]); ib=np.array([x[0].trainIdx for x in g]); da=ray(ca,A['n'][ia]); db=ray(cb,B['n'][ib]); da/=np.linalg.norm(da,axis=1)[:,None]; db/=np.linalg.norm(db,axis=1)[:,None]
        w=cb['c']-ca['c']; ab=(da*db).sum(1); den=1-ab**2; ang=np.degrees(np.arccos(np.clip(ab,-1,1))); s=((da@w)-ab*(db@w))/np.maximum(den,1e-9); t=(ab*(da@w)-(db@w))/np.maximum(den,1e-9)
        P=ca['c']+da*s[:,None]; Q=cb['c']+db*t[:,None]; gap=np.linalg.norm(P-Q,axis=1); ok=(s>2)&(t>2)&(ang>1.2)&(gap/np.minimum(s,t)*min(A['f'],B['f'])<2.5)
        for i,p,a_ in zip(ia[ok],((P+Q)/2)[ok],ang[ok]): E[i].append((p,a_))
    X=np.zeros((len(E),3)); v=np.zeros(len(E),int)
    for i,e in enumerate(E):
        if len(e)<2: continue
        p=np.array([q[0] for q in e]); w=np.array([q[1] for q in e]); c=p[np.argmin([np.median(np.linalg.norm(p-q,axis=1)) for q in p])]; g=np.linalg.norm(p-c,axis=1)<.35
        if g.sum()>=2: X[i]=(p[g]*w[g,None]).sum(0)/w[g].sum(); v[i]=g.sum()
    ok=(v>=2)&(np.abs(X[:,0])<16)&(X[:,1]>-4.6)&(X[:,1]<16)&(X[:,2]>-45)&(X[:,2]<22); return k,dict(X=X[ok],D=A['d'][ok].astype(np.uint8),v=v[ok],cam=ca['c'])
if __name__=='__main__':
    t=time.time(); C=cams(); 
    with Pool(6) as Q:
        F=dict(Q.map(feats,[(k,C[k],1100) for k in C],chunksize=2)); print('features',round(time.time()-t),flush=True)
        O=np.array([0,5,-4.]); vd={k:(C[k]['c']-O)/np.linalg.norm(C[k]['c']-O) for k in C}; dist={k:np.linalg.norm(C[k]['c']-O) for k in C}; ang=lambda j,k:np.degrees(np.arccos(np.clip(vd[j]@vd[k],-1,1)))
        near={}
        for k in C:
            cand=sorted([j for j in C if j!=k and 1.2<ang(j,k)<32 and .4<dist[j]/dist[k]<2.5],key=lambda j:abs(ang(j,k)-7)); pick=[]
            for j in cand:                                  # not several from one standpoint
                if all(np.linalg.norm(C[j]['c']-C[i]['c'])>.25 for i in pick) or len(cand)<=16: pick.append(j)
            near[k]=pick[:16]
        print({k:len(v) for k,v in near.items()})
        L=dict(Q.map(lift,[(k,{j:F[j] for j in [k]+near[k]},{j:C[j] for j in [k]+near[k]},near[k]) for k in C],chunksize=1))
    L={k:v for k,v in L.items() if len(v['X'])>=40}; pickle.dump(L,open('lift.pkl','wb')); print(len(L),{k:len(v['X']) for k,v in sorted(L.items())},round(time.time()-t),'s')
