"""Markerless refinement experiment: slide the edges of the standing parts of the model onto the edges of the picture.
Known, as on the phone: camera calibration and the vertical. Unknown: facing and position (4 numbers). CPU only, no learning.

  python -X utf8 edge_refine.py run [starts per photo] [processes]     needs cache/photos.pkl from er_data.py; writes cache/result.json
  python -X utf8 edge_refine.py table                                  success and false-lock rates per monument
Method: Canny edges -> one distance map per edge direction (8) -> score of a pose = share of model edge points that lie on a picture edge of the same
direction -> wide sampled search in three rounds -> Gauss-Newton along the edge normals -> model edges drawn again from the new place -> accept or refuse.
Start: solved pose moved 0.3 to 1 m in a random direction and turned 1 to 3 degrees about the pivot (mode "wide"), or the error that careful
marking of the four marks leaves behind (mode "mark")."""
import json,os,pickle,sys,time
import numpy as np,cv2
from er_render import *
BINS=8; CAP=16.; FMAX=800.; CONTRAST=float(os.environ.get('CONTRAST','1')); PULL=.004
CAT={m['id']:m for m in json.load(open(BASE+'/catalog.json',encoding='utf8'))['experiences']}
def pivot(m):
    c=m['calibration']; a=c.get('anchors') or [[l['x'],l['y'],l['z']] for l in c['landmarks']]; return np.mean(a,0)
class Maps:
    """What the phone would compute once per camera picture: about 10 ms for 960x540 with OpenCV."""
    def __init__(s,im):
        g=cv2.GaussianBlur(im,(0,0),1.2); gx=cv2.Sobel(g,cv2.CV_32F,1,0); gy=cv2.Sobel(g,cv2.CV_32F,0,1); mag=np.hypot(gx,gy); hi=max(30.,np.percentile(mag,90)); e=cv2.Canny(gx.astype(np.int16),gy.astype(np.int16),hi*.45,hi,L2gradient=True)>0
        # Only edges that continue: short scraps are grass, gravel and leaves.
        n,l,st,_=cv2.connectedComponentsWithStats(e.astype(np.uint8),connectivity=8); e&=st[l,4]>=12; ang=np.arctan2(gy,gx)%np.pi; b=np.floor(ang/np.pi*BINS).astype(int)%BINS; s.h,s.w=im.shape; s.dt=np.empty((BINS,s.h,s.w),np.float32)
        for k in range(BINS):
            on=e&((b==k)|(((ang/np.pi*BINS-k-.5+BINS/2)%BINS-BINS/2).__abs__()<.95)); s.dt[k]=np.minimum(cv2.distanceTransform((~on).astype(np.uint8),cv2.DIST_L2,5),CAP) if on.any() else CAP
        s.e=e; s.ang=ang; s.maps={}
    def gain(s,sigma):
        """How well a pixel matches, minus what the surroundings offer by chance: grass and rubble match everything and prove nothing."""
        if sigma not in s.maps:
            g=np.exp(-.5*(s.dt/sigma)**2); s.maps[sigma]=g-CONTRAST*np.stack([cv2.blur(a,(61,61)) for a in g]) if CONTRAST else g
        return s.maps[sigma]
class Pose:
    """q = (turn about the pivot, dx, dy, dz of the monument), relative to the starting view M."""
    def __init__(s,M,piv,f,cx,cy): s.M,s.piv,s.f,s.cx,s.cy=M,np.asarray(piv,float),f,cx,cy
    def world(s,q,X):
        q=np.atleast_2d(q); c,n=np.cos(q[:,0])[:,None],np.sin(q[:,0])[:,None]; x=X-s.piv; return np.stack([c*x[:,0]+n*x[:,2]+s.piv[0]+q[:,1:2],x[:,1]+s.piv[1]+q[:,2:3],-n*x[:,0]+c*x[:,2]+s.piv[2]+q[:,3:4]],-1)
    def cam(s,q,X): return s.world(q,X)@s.M[:3,:3].T+s.M[:3,3]
    def view(s,q): c,n=np.cos(q[0]),np.sin(q[0]); T=np.eye(4); T[:3,:3]=[[c,0,n],[0,1,0],[-n,0,c]]; T[:3,3]=s.piv+q[1:]-T[:3,:3]@s.piv; return s.M@T
    def pix(s,q,X):
        C=s.cam(q,X); z=np.maximum(-C[...,2],.05); return C[...,0]/z*s.f+s.cx,-C[...,1]/z*s.f+s.cy,C,z
    def lines(s,q,X,T):
        """Pixel position and direction number of every edge point, for many poses at once."""
        u,v,C,z=s.pix(q,X); q=np.atleast_2d(q); c,n=np.cos(q[:,0])[:,None],np.sin(q[:,0])[:,None]; D=np.stack([c*T[:,0]+n*T[:,2],np.broadcast_to(T[:,1],u.shape),-n*T[:,0]+c*T[:,2]],-1)@s.M[:3,:3].T
        du=D[...,0]*z+C[...,0]*D[...,2]; dv=-(D[...,1]*z+C[...,1]*D[...,2]); return u,v,np.arctan2(du,-dv)%np.pi,-C[...,2]>.3
def score(m,P,q,X,T,sigma):
    u,v,a,ok=P.lines(q,X,T); x=np.nan_to_num(u,nan=-9).clip(-9,m.w+9).astype(int); y=np.nan_to_num(v,nan=-9).clip(-9,m.h+9).astype(int); ok&=(x>=0)&(y>=0)&(x<m.w)&(y<m.h); b=np.minimum((a/np.pi*BINS).astype(int),BINS-1)
    g=m.gain(sigma)[b,np.where(ok,y,0),np.where(ok,x,0)]; n=ok.sum(1); return (g*ok).sum(1)/np.maximum(n,.5*len(X))
def polish(m,P,q,X,T,reach=6,rounds=8,prior=None):
    """Gauss-Newton: each edge point moves along its normal to the nearest picture edge of the same direction."""
    q=q.copy()
    for it in range(rounds):
        u,v,a,ok=[z[0] for z in P.lines(q,X,T)]; nx,ny=np.cos(a),np.sin(a); b=np.minimum((a/np.pi*BINS).astype(int),BINS-1); best=np.full(len(X),99.); r=reach if it<3 else 3
        for s in sorted(np.arange(-r,r+.1,.5),key=abs):
            x=(u+s*nx); y=(v+s*ny); i=ok&(x>=0)&(y>=0)&(x<m.w)&(y<m.h)&(best>90); j=np.flatnonzero(i); on=m.dt[b[j],y[j].astype(int),x[j].astype(int)]<.6; best[j[on]]=s
        g=best<90
        if g.sum()<40: return q
        # numeric derivative of the pixel position with the four unknowns
        J=np.empty((g.sum(),4)); u0,v0=u[g],v[g]
        for k,h in enumerate((1e-4,1e-3,1e-3,1e-3)): d=q.copy(); d[k]+=h; uu,vv,_,_=P.pix(d,X[g]); J[:,k]=((uu[0]-u0)*nx[g]+(vv[0]-v0)*ny[g])/h
        w=1/(1+(best[g]/1.5)**2); A=(J*w[:,None]).T@J; y=(J*w[:,None]).T@best[g]
        if prior is not None: W=prior[1]*.5; A=A+W; y=y+W@(prior[0]-q)       # pixels of one-sigma noise about 1.4, many points share one stone
        A[np.diag_indices(4)]+=1e-6*np.trace(A)+1e-9; st=np.linalg.solve(A,y); st=np.clip(st,[-.03,-.4,-.4,-.4],[.03,.4,.4,.4]); q=q+st
        if abs(st[0])<1e-5 and np.abs(st[1:]).max()<1e-3: break
    return q
def pull(q,W): return 0 if W is None else PULL*np.einsum('ij,jk,ik->i',np.atleast_2d(q),W,np.atleast_2d(q))
def search(m,P,box,X,T,rng,centre=None,L=None):
    """Three rounds of sampling, each closer around the twelve best. L: Cholesky factor of the marking error instead of a box."""
    n=min(len(X),260); i=rng.choice(len(X),n,False); Xs,Ts=X[i],T[i]
    W=None if L is None else np.linalg.inv(L@L.T); draw=lambda c,k,s:(c+(rng.normal(size=(k,4))@L.T*1.3*s if L is not None else rng.uniform(-1,1,(k,4))*box*s))
    Q=np.vstack([np.zeros((1,4)),draw(np.zeros(4),2500,1.)]); r=np.concatenate([score(m,P,Q[j:j+500],Xs,Ts,7.) for j in range(0,len(Q),500)])-pull(Q,W); wide=(Q,r)
    for s,sg in((.3,4.),(.1,2.)):
        top=[]; o=np.argsort(-r)
        for j in o:
            if all(np.abs((Q[j]-Q[t])/box).max()>s*.5 for t in top): top.append(j)
            if len(top)==12: break
        C=Q[top]; Q=np.vstack([C]+[draw(c,130,s) for c in C]); Q=np.clip(Q,-1.25*box,1.25*box) if L is None else Q; r=np.concatenate([score(m,P,Q[j:j+500],Xs,Ts,sg) for j in range(0,len(Q),500)])-pull(Q,W)
    top=[]
    for j in np.argsort(-r):
        if all(np.abs((Q[j]-Q[t])/box).max()>.08 for t in top): top.append(j)
        if len(top)==8: break
    return Q[top],wide
def refine(m,P,box,V,F,N,E,rng,L=None,half=2.):
    """Returns the found pose and the numbers on which it is accepted or refused."""
    prior=None if L is None else (np.zeros(4),np.linalg.inv(L@L.T))
    def look(q): D,w=raster(V,F,P.view(q),P.f/half,P.cx/half,P.cy/half,int(m.w/half),int(m.h/half)); return visible(E,N,D,w,P.view(q),P.f,P.cx,P.cy,k=half,rng=rng,most=1000)
    q=np.zeros(4); X,T=look(q)
    if len(X)<60: return None
    # directions are given for the untouched model, so the view above already contains q
    Q,_=search(m,P,box,X,T,rng,L=L); R=[polish(m,P,c,X,T,prior=prior) for c in Q]; s=score(m,P,np.array(R),X,T,1.5)-pull(np.array(R),None if prior is None else prior[1]); o=np.argsort(-s); q=R[o[0]]
    X,T=look(q)
    if len(X)<60: return None
    R=[polish(m,P,R[j],X,T,prior=prior) for j in o]; s=score(m,P,np.array(R),X,T,1.5)-pull(np.array(R),None if prior is None else prior[1]); j=int(np.argmax(s)); q=R[j]; u,v,_,_=P.pix(q,X)
    away=[np.median(np.hypot(P.pix(c,X)[0]-u,P.pix(c,X)[1]-v)) for c in R]; rival=max([s[k] for k in range(len(R)) if away[k]>5],default=0)
    # the same edges at 400 other poses in the search window: how much would chance give here?
    B=rng.uniform(-1,1,(400,4))*box if L is None else rng.normal(size=(400,4))@L.T*2; uu,vv,_,_=P.pix(B,X[::4]); far=np.median(np.hypot(uu-u[:,::4],vv-v[:,::4]),1)>8; bg=score(m,P,q+B,X,T,1.5)
    bg=bg[far] if far.sum()>20 else bg; ok=lambda a:a[(u[0]>0)&(u[0]<m.w)&(v[0]>0)&(v[0]<m.h)]; su,sv=ok(u[0]),ok(v[0])
    return dict(q=q.tolist(),s=float(score(m,P,q,X,T,1.5)[0]),rival=float(rival),bg=float(bg.mean()),z=float((s[j]-bg.mean())/(bg.std()+.01)),n=len(X),spread=float(min(np.ptp(su)/m.w,np.ptp(sv)/m.h)) if len(su)>9 else 0.)
def shrunk(p):
    s=min(1,max(FMAX/p['f'],400/max(p['im'].shape))); im=p['im'] if s==1 else cv2.resize(p['im'],None,fx=s,fy=s,interpolation=cv2.INTER_AREA); return im,p['f']*s,p['cx']*s,p['cy']*s
def marking(m,eye,rng,sd=.3):
    """Error (turn, x, y, z of the pivot) left by marking the four marks from here and from a second place 5 steps aside. Linear model of Registration.kt."""
    L=[(l['x'],l['y'],l['z']) for l in m['calibration']['landmarks']]; pv=pivot(m); side=np.array([eye[2]-pv[2],-(eye[0]-pv[0])]); side/=np.linalg.norm(side)+1e-9; J=[]
    for k in(0,3.5):
        for x,y,z in L: ox,oz=eye[0]+k*side[0],eye[2]+k*side[1]; qx,qz=x-ox,z-oz; r2=qx*qx+qz*qz; ax,az=-qz/r2,qx/r2; J.append([ax*(z-pv[2])-az*(x-pv[0]),ax,az])
    J=np.array(J); s=np.radians(sd); C=np.linalg.inv(J.T@J)*s*s; fl=L[m['calibration'].get('floorLandmark',0)]; d=np.hypot(fl[0]-eye[0],fl[2]-eye[2]); K=np.zeros((4,4)); i=[0,1,3]; K[np.ix_(i,i)]=C; K[2,2]=(d*s)**2/2+.02**2; return np.linalg.cholesky(K+1e-10*np.eye(4))
_G={}
def job(a):
    p,starts,mode,seed=a; cv2.setNumThreads(1); rng=np.random.default_rng(seed); m=CAT[p['id']]
    if p['id'] not in _G: _G.clear(); V,F,N=glb(p['id']); _G[p['id']]=(V,F,N,edges(V,F,N))
    V,F,N,E=_G[p['id']]; im,f,cx,cy=shrunk(p); mp=Maps(im); pv=pivot(m); M=p['V']; eye=-M[:3,:3].T@M[:3,3]; h,w=im.shape; D,who=raster(V,F,M,f/2,cx/2,cy/2,w//2,h//2); Xt,Tt=visible(E,N,D,who,M,f,cx,cy,k=2.,most=1000,rng=rng); out=[]
    if len(Xt)<60: return [dict(id=p['id'],key=p['key'],mode=mode,few=len(Xt))]
    P0=Pose(M,pv,f,cx,cy); true=float(score(mp,P0,np.zeros((1,4)),Xt,Tt,1.5)[0]); dist=float(np.linalg.norm(pv-eye)); u0,v0,C0,z0=P0.pix(np.zeros(4),Xt)
    L=None
    if mode=='mark': 
        if not m['calibration'].get('landmarks'): return []
        L=marking(m,eye,rng)
        if np.sqrt((L[0]**2).sum())>np.radians(4) or np.hypot(*np.sqrt((L**2).sum(1))[[1,3]])>.8: return []      # the app itself refuses these
    for k in range(starts):
        if mode=='wide': d=rng.normal(size=3); d*=rng.uniform(.3,1)/np.linalg.norm(d); e=np.r_[np.radians(rng.uniform(1,3))*rng.choice([-1,1]),d]; box=np.r_[np.radians(3.3),1.05,1.05,1.05]
        else: e=L@rng.normal(size=4); box=np.maximum(2.5*np.sqrt((L**2).sum(1)),[.003,.02,.02,.02])
        start=P0.view(e); P=Pose(start,pv,f,cx,cy); t=time.time(); r=refine(mp,P,box,V,F,N,E,rng,L=L)
        def off(W): C=Xt@W[:3,:3].T+W[:3,3]; g=np.degrees(np.arccos(np.clip((C*C0[0]).sum(1)/np.linalg.norm(C,axis=1)/np.linalg.norm(C0[0],axis=1),-1,1))); return float(np.median(g)),float(np.linalg.norm((W[:3,:3]@pv+W[:3,3])-(M[:3,:3]@pv+M[:3,3]))),float(np.degrees(np.arccos(np.clip((np.trace(W[:3,:3]@M[:3,:3].T)-1)/2,-1,1))))
        o=dict(id=p['id'],key=p['key'],mode=mode,dist=round(dist,1),true=round(true,3),start=off(start),sec=round(time.time()-t,2))
        if r: o.update({a:(round(b,4) if isinstance(b,float) else b) for a,b in r.items()}); W=P.view(np.array(r['q'])); o['end']=off(W); o['where']=(np.linalg.inv(M)@W)[:3].round(4).tolist()
        out.append(o)
    return out
def chosen():
    P=pickle.load(open(HERE+'/cache/photos.pkl','rb')); out=[]; rng=np.random.default_rng(4)
    for id in sorted({p['id'] for p in P}):
        v=CAT[id]['viewing']; pv=pivot(CAT[id]); mine=[]
        for p in P:
            if p['id']!=id: continue
            M=p['V']; eye=-M[:3,:3].T@M[:3,3]; d=np.linalg.norm(pv-eye)
            if p['key']!='sim' and not (.7*v['minMetres']<d<1.1*v['maxMetres'] and eye[2]>pv[2]-2 and p['f']<2600): continue
            mine.append(p)
        rng.shuffle(mine); out+=mine[:24]
    return out
if __name__=='__main__':
    if sys.argv[1]=='run':
        from multiprocessing import Pool
        n=int(sys.argv[2]); J=[(p,n,mode,100*i+(mode=='mark')) for i,p in enumerate(chosen()) for mode in('wide','mark')]; print(len(J),'jobs',flush=True); t=time.time(); R=[]
        with Pool(int(sys.argv[3])) as Q:
            for i,r in enumerate(Q.imap(job,J)):
                R+=r
                if i%20==0: print(i,round(time.time()-t),flush=True); json.dump(R,open(HERE+'/cache/result.json','w'))
        json.dump(R,open(HERE+'/cache/result.json','w')); print('done',len(R),round(time.time()-t))
    else:
        import er_table; er_table.main()
