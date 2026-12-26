import sqlite3,numpy as np,cv2,pycolmap,pickle,collections,time,sys
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
from picks import get,PLAN
T0=time.time(); F0=lambda k:2.59 if k==146 else .6645; WP=.03; RAW=[0]; PK=[0]; PH={59,82,97,98,139,140,141,145,146,181,183,184,185,186,187}
c=sqlite3.connect('db2.db'); ID={i:int(n[:3]) for i,n in c.execute('select image_id,name from images')}
SZ={int(n[:3]):(w,h) for n,w,h in c.execute('select i.name,c.width,c.height from images i join cameras c on i.camera_id=c.camera_id')}
KP={ID[i]:np.frombuffer(d,np.float32).reshape(r,-1)[:,:2].astype(float) for i,r,d in c.execute('select image_id,rows,data from keypoints')}
par={}
def find(a):
    while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
    return a
SKIP={82,181,50,45,97,191,0}
for p,r,d in c.execute('select pair_id,rows,data from two_view_geometries where rows>=14'):
    b=p%2147483647; a=(p-b)//2147483647; a,b=ID[a],ID[b]
    if a in SKIP or b in SKIP: continue
    for i,j in np.frombuffer(d,np.uint32).reshape(-1,2): par[find((a,int(i)))]=find((b,int(j)))
G=collections.defaultdict(list)
for q in list(par): G[find(q)].append(q)
TR=[]
for g in G.values():
    ks=[k for k,_ in g]; 
    if len(set(ks))==len(ks)>=2: TR.append({k:KP[k][i] for k,i in g})
pk=get(); names=list(pk); TR=[{k:np.array(v,float) for k,v in pk[n].items()} for n in names]+TR; NP=len(names); print('tracks',len(TR))
S={k:max(SZ[k]) for k in SZ}
# camera: rvec,t,f/S,k
R0=pycolmap.Reconstruction('sp2/0'); I={int(i.name[:3]):i for i in R0.images.values() if i.has_pose}; C={}
def tri(d,C):
    A=[]
    for k,u in d.items():
        r=C[k]; K=np.array([[r[6]*S[k],0,SZ[k][0]/2],[0,r[6]*S[k],SZ[k][1]/2+r[8]*S[k]],[0,0,1]]); n=cv2.undistortPoints(np.array([[u]],float),K,np.array([r[7],0,0,0.]))[0,0]; P=np.c_[cv2.Rodrigues(r[:3])[0],r[3:6]]; A+=[n[0]*P[2]-P[0],n[1]*P[2]-P[1]]
    v=np.linalg.svd(np.array(A))[2][-1]; return v[:3]/v[3]
def proj(r,X,k):
    Y=X@cv2.Rodrigues(r[:3])[0].T+r[3:6]; x=Y[:,0]/Y[:,2]; y=Y[:,1]/Y[:,2]; q=1+r[7]*(x*x+y*y); f=r[6]*S[k]; return np.c_[f*x*q+SZ[k][0]/2,f*y*q+SZ[k][1]/2+r[8]*S[k]],Y[:,2]
for k,i in I.items():
    P=i.cam_from_world().matrix(); C[k]=np.r_[cv2.Rodrigues(P[:,:3])[0].ravel(),P[:,3],.6645 if k in PH else i.camera.params[0]/S[k],0 if k in PH else i.camera.params[3],0.]
# to plan frame (x north, y up, z east) from picks
X={n:tri({k:u for k,u in pk[n].items() if k in C},{k:np.r_[C[k][:6],I[k].camera.params[0]/S[k],I[k].camera.params[3],0.] for k in C}) for n in names if sum(k in C for k in pk[n])>1}
a=X['ledSE']; ex=X['NEtop']-a; up=X['ledSE']-X['baseSE']; ex/=np.linalg.norm(ex); up-=ex*(up@ex); up/=np.linalg.norm(up); ez=np.cross(ex,up); s=55.5/np.linalg.norm(X['NEtop']-a); A=np.stack([ex,up,ez]); o=a-A.T@np.array([-27.75,6.2,0])/s*1.0
o=a; off=np.array([-27.75,6.2,0])   # Y = s*A*(X-o)+off
for k in C:
    R=cv2.Rodrigues(C[k][:3])[0]; cen=s*A@(-R.T@C[k][3:6]-o)+off; R=R@A.T; C[k][:3]=cv2.Rodrigues(R)[0].ravel(); C[k][3:6]=-R@cen
def solve(C,TR,it=15,verbose=1):
    ks=sorted(C); ci={k:i for i,k in enumerate(ks)}; X=[];ob=[];keep=[]
    for t,d in enumerate(TR):
        d={k:u for k,u in d.items() if k in C}
        if len(d)<2: continue
        v=tri(d,C); e=[]
        for k,u in d.items():
            q,z=proj(C[k],v[None],k); e.append(np.linalg.norm(q[0]-u) if z[0]>1 else 1e9)
        if max(e)>(200 if t<NP else 25) or not np.isfinite(v).all(): continue
        for k,u in d.items(): ob.append((ci[k],len(X),*u))
        X.append(v); keep.append(t)
    X=np.array(X); ob=np.array(ob); oc=ob[:,0].astype(int); ox=ob[:,1].astype(int); nC=len(ks)
    PK[0]=sum(t<NP for t in keep); pri=[(i,PLAN[names[t]]) for i,t in enumerate(keep) if t<NP and names[t] in PLAN]
    def f(p):
        cam=p[:9*nC].reshape(nC,9); Y=p[9*nC:].reshape(-1,3); r=np.empty((len(ob),2))
        for i,k in enumerate(ks):
            w=oc==i; q,z=proj(cam[i],Y[ox[w]],k); r[w]=(q-ob[w,2:])/(S[k]/1600)
        n2=(r**2).sum(1)/2.25; g=np.sqrt(2.25*2*(np.sqrt(1+n2)-1)/np.maximum(n2*2.25,1e-12)); RAW[0]=r; e=[(r*g[:,None]*np.where(ox<PK[0],3.,1.)[:,None]).ravel()]
        for i,k in enumerate(ks): e.append([(cam[i,6]-F0(k))/(.1 if k==146 else .006)/F0(k)*2 if k in PH else 0,(cam[i,7])/.03*2 if k in PH else cam[i,7]/.1,cam[i,8]/(.2 if k==37 else .001)])
        for i,(x,z) in pri: e.append([(Y[i,0]-x)/WP if x is not None else 0,(Y[i,2]-z)/WP])
        ix={names[t]:i for i,t in enumerate(keep) if t<NP}
        e.append([(Y[ix['ledSE'],1]-6.2)/.02 if 'ledSE' in ix else 0,(Y[ix['ledN'],1]-Y[ix['ledSE'],1])/.02 if 'ledSE' in ix and 'ledN' in ix else 0])
        e.append(np.where(PL,Y[:,2]/.12,0))
        return np.concatenate(e)
    n=9*nC+3*len(X); m=2*len(ob)+3*nC+2*len(pri)+2+len(X); J=lil_matrix((m,n),dtype=int); r=np.arange(len(ob))
    for j in range(9): J[2*r,9*oc+j]=1; J[2*r+1,9*oc+j]=1
    for j in range(3): J[2*r,9*nC+3*ox+j]=1; J[2*r+1,9*nC+3*ox+j]=1
    b=2*len(ob)
    for i in range(nC): J[b+3*i,9*i+6]=1; J[b+3*i+1,9*i+7]=1; J[b+3*i+2,9*i+8]=1
    b+=3*nC
    for q,(i,_) in enumerate(pri): J[b+2*q,9*nC+3*i]=1; J[b+2*q+1,9*nC+3*i+2]=1
    J[m-2-len(X):m-len(X),9*nC:9*nC+3*min(len(X),NP)]=1
    J[m-len(X)+np.arange(len(X)),9*nC+3*np.arange(len(X))+2]=1; PL=(np.abs(X[:,2])<.75)&(X[:,1]>1.6)&(X[:,0]>-27.7)&(X[:,0]<27.8)&((X[:,1]<4.4)|(X[:,0]<-13)|(X[:,0]>12))&(np.arange(len(X))>=NP); print('plane',PL.sum())
    s=least_squares(f,np.r_[np.concatenate([C[k] for k in ks]),X.ravel()],jac_sparsity=J,x_scale='jac',max_nfev=it,method='trf')
    cam=s.x[:9*nC].reshape(nC,9); Y=s.x[9*nC:].reshape(-1,3); f(s.x); e=np.linalg.norm(RAW[0],axis=1)
    if verbose: print(len(ks),'cams',len(X),'pts med',np.median(e).round(2),'90%',np.percentile(e,90).round(1),round(time.time()-T0),'s',flush=True)
    bad={(keep[int(ox[i])]) for i in np.where(e>5)[0]}-set(range(NP))
    return {k:cam[i] for k,i in ci.items()},dict(zip(keep,Y)),bad
d=pickle.load(open('ba7.pkl','rb')); C=d['C']; C[146][6]=2.59; R=cv2.Rodrigues(C[146][:3])[0]; q=-R.T@C[146][3:6]; q[2]+=10.3; C[146][3:6]=-R@q; TR=[p if t<NP else q for t,(p,q) in enumerate(zip(TR,d['TR']))];C,Y,bad=solve(C,TR,10); 
for rnd in range(1):
    TR=[({} if t in bad else d) for t,d in enumerate(TR)]; add=[]
    for k in SZ:
        if k in C or k in SKIP: continue
        q=[(Y[t],d[k]) for t,d in enumerate(TR) if t in Y and k in d]
        if len(q)<25:   # points seen by one solved photo: put them on the flat east wall
            for t,d in enumerate(TR):
                if t in Y or k not in d: continue
                for j in d:
                    if j in C:
                        r=C[j]; K=np.array([[r[6]*S[j],0,SZ[j][0]/2],[0,r[6]*S[j],SZ[j][1]/2+r[8]*S[j]],[0,0,1]]); n=cv2.undistortPoints(np.array([[d[j]]],float),K,np.array([r[7],0,0,0.]))[0,0]; R=cv2.Rodrigues(r[:3])[0]; o=-R.T@r[3:6]; v=R.T@np.r_[n,1]
                        X=o+v*(-o[2]/v[2])
                        if v[2]<0 and -28<X[0]<28 and 0<X[1]<16 and not(-14<X[0]<0): q.append((X,d[k]))
                        break
        if len(q)<8: continue
        A3=np.array([a for a,_ in q]); A2=np.array([b for _,b in q])
        best=None
        for F in ([F0(k)] if k in PH else [1.0,1.1,1.2] if k==36 else np.arange(.8,2.6,.1)):
            K=np.array([[F*S[k],0,SZ[k][0]/2],[0,F*S[k],SZ[k][1]/2],[0,0,1]]); ok,rv,tv,inl=cv2.solvePnPRansac(A3,A2,K,None,iterationsCount=4000,reprojectionError=8*S[k]/1600,flags=cv2.SOLVEPNP_SQPNP)
            if ok and inl is not None and (best is None or len(inl)>best[0]): best=(len(inl),np.r_[rv.ravel(),tv.ravel(),F,0.,0.])
        print('try',k,len(q),best and best[0])
        if best and best[0]>=25: C[k]=best[1]; add.append(k)
    C,Y,bad=solve(C,TR,14)
    if not add and not bad: break
pickle.dump(dict(C=C,Y=Y,TR=TR,names=names,SZ=SZ),open('ba8.pkl','wb'))
for n,t in zip(names,range(NP)):
    if 0: pass
    if t in Y: print(n,Y[t].round(2),{k:tuple(int(v) for v in np.round(proj(C[k],Y[t][None],k)[0][0]-u)) for k,u in TR[t].items() if k in C})
for k in sorted(C): R=cv2.Rodrigues(C[k][:3])[0]; print(k,'at',(-R.T@C[k][3:6]).round(1),'f',C[k][6].round(3),'k',C[k][7].round(3),'cy',C[k][8].round(3),'pts',sum(k in TR[t] for t in Y))
