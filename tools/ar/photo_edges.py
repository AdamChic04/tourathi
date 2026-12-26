"""Finds the edges of the standing parts of a model and the edges in a photograph, and slides one onto the other. numpy and OpenCV only.
Used by simulation_match.py. Only parts found or measured at the site (evidence 255) are used: a photo cannot show the rest."""
import json,struct
from pathlib import Path
import cv2
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
BINS=8; CAP=16.; CONTRAST=1.
def glb(id,keep=(255,)):
    b=open(ROOT/f'assets/ar/{id}/model.glb','rb').read(); n,=struct.unpack('<I',b[12:16]); d=json.loads(b[20:20+n]); base=28+n
    T={5120:'<i1',5121:'<u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; W={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def acc(i):
        a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); w=W[a['type']]
        return np.ndarray((a['count'],w),t,b,base+v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride') or t.itemsize*w,t.itemsize)).copy()
    p=d['meshes'][0]['primitives'][0]; V=acc(p['attributes']['POSITION']).astype(float); F=acc(p['indices']).reshape(-1,3).astype(np.int64)
    if 'COLOR_0' in p['attributes']: F=F[np.isin(acc(p['attributes']['COLOR_0'])[F[:,0],3],keep)]
    N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); a=np.linalg.norm(N,axis=1); ok=a>1e-9; return V,F[ok],N[ok]/a[ok,None]
def edges(V,F,N,crease=25,step=.12,most=60000):
    """Sample points on mesh edges: position, direction, normals of the two faces (second = NaN on a free border)."""
    _,w=np.unique(np.round(V/.002).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); G=w[F]; pos=np.zeros((w.max()+1,3)); pos[w]=V
    E=np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]); f=np.tile(np.arange(len(F)),3); E.sort(axis=1); ok=E[:,0]!=E[:,1]; E,f=E[ok],f[ok]
    key=E[:,0]*(w.max()+1)+E[:,1]; o=np.argsort(key,kind='stable'); key,E,f=key[o],E[o],f[o]; first=np.r_[True,key[1:]!=key[:-1]]; start=np.flatnonzero(first); count=np.diff(np.r_[start,len(key)])
    a=f[start]; b=np.where(count>1,f[np.minimum(start+1,len(f)-1)],-1); n1=N[a]; n2=np.where(b[:,None]>=0,N[b],np.nan); dot=np.nansum(n1*n2,1)
    P,Q=pos[E[start,0]],pos[E[start,1]]; L=np.linalg.norm(Q-P,axis=1)
    sharp=(count!=2)|(dot<np.cos(np.radians(crease))); curved=(count==2)&~sharp&(dot<np.cos(np.radians(4)))   # facets of a round shaft: only useful as an outline
    use=(sharp|curved)&(L>.03); P,Q,L,n1,n2,sharp=P[use],Q[use],L[use],n1[use],n2[use],sharp[use]
    s=max(step,L.sum()/most); k=np.maximum(1,np.round(L/s)).astype(int); i=np.repeat(np.arange(len(L)),k); t=(np.arange(len(i))-np.repeat(np.cumsum(k)-k,k)+.5)/k[i]
    return dict(X=P[i]+t[:,None]*(Q-P)[i],T=((Q-P)/L[:,None])[i],n1=n1[i],n2=n2[i],sharp=sharp[i])
def clip(P,near):
    """Cuts triangles at the near plane. P: (n,3,3) in camera space with depth = -z. Returns triangles and their source index."""
    d=-P[:,:,2]; behind=d<near; c=behind.sum(1); out=[P[c==0]]; src=[np.flatnonzero(c==0)]
    for k in (1,2):
        i=np.flatnonzero(c==k)
        if not len(i): continue
        q=P[i]; lone=np.argmax(behind[i]==(k==1),axis=1); r=np.arange(len(i)); A,B,C=q[r,lone],q[r,(lone+1)%3],q[r,(lone+2)%3]
        cut=lambda a,b:a+((near+a[:,2])/(a[:,2]-b[:,2]))[:,None]*(b-a)
        ab,ac=cut(A,B),cut(A,C)
        if k==2: out.append(np.stack([A,ab,ac],1)); src.append(i)
        else: out+= [np.stack([ab,B,C],1),np.stack([ab,C,ac],1)]; src+=[i,i]
    return np.concatenate(out),np.concatenate(src)
def raster(V,F,M,f,cx,cy,w,h,near=.25,chunk=2_000_000):
    """Depth (metres, inf = empty) and triangle number per pixel. M: 4x4 view matrix, OpenGL axes."""
    C=V@M[:3,:3].T+M[:3,3]; T,src=clip(C[F],near); z=-T[:,:,2]; u=T[:,:,0]/z*f+cx; v=-T[:,:,1]/z*f+cy; iz=1/z
    x0=np.clip(np.ceil(u.min(1)-.5),0,w).astype(int); x1=np.clip(np.floor(u.max(1)-.5),-1,w-1).astype(int); y0=np.clip(np.ceil(v.min(1)-.5),0,h).astype(int); y1=np.clip(np.floor(v.max(1)-.5),-1,h-1).astype(int)
    area=(u[:,1]-u[:,0])*(v[:,2]-v[:,0])-(u[:,2]-u[:,0])*(v[:,1]-v[:,0]); nx=x1-x0+1; ny=y1-y0+1; ok=np.flatnonzero((nx>0)&(ny>0)&(np.abs(area)>1e-9))
    best=np.zeros(w*h); who=np.full(w*h,-1,np.int64)
    # Tall or wide triangles are cut into rows, so that a thin slanted one does not cost its whole box.
    row_t=np.repeat(ok,ny[ok]); row_y=np.arange(len(row_t))-np.repeat(np.cumsum(ny[ok])-ny[ok],ny[ok])+y0[row_t]; yc=row_y+.5
    lo=np.full(len(row_t),1e9); hi=np.full(len(row_t),-1e9)
    for a in range(3):
        b=(a+1)%3; ya,yb=v[row_t,a],v[row_t,b]; hit=(np.minimum(ya,yb)<=yc)&(np.maximum(ya,yb)>=yc)&(ya!=yb); x=u[row_t,a]+(yc-ya)/np.where(ya==yb,1,yb-ya)*(u[row_t,b]-u[row_t,a]); lo=np.where(hit,np.minimum(lo,x),lo); hi=np.where(hit,np.maximum(hi,x),hi)
    a=np.clip(np.ceil(lo-.5),0,w).astype(int); b=np.clip(np.floor(hi-.5),-1,w-1).astype(int); n=np.maximum(0,b-a+1); on=n>0; row_t,row_y,a,n=row_t[on],row_y[on],a[on],n[on]; ends=np.cumsum(n); s=0
    while s<len(n):
        e=max(s+1,int(np.searchsorted(ends,(ends[s-1] if s else 0)+chunk))); m=n[s:e]; r=np.repeat(np.arange(s,e),m); x=np.arange(len(r))-np.repeat(np.cumsum(m)-m,m)+a[r]; t=row_t[r]; y=row_y[r]
        dx=x+.5-u[t,0]; dy=y+.5-v[t,0]; b1=(dx*(v[t,2]-v[t,0])-dy*(u[t,2]-u[t,0]))/area[t]; b2=(dy*(u[t,1]-u[t,0])-dx*(v[t,1]-v[t,0]))/area[t]; q=iz[t,0]+b1*(iz[t,1]-iz[t,0])+b2*(iz[t,2]-iz[t,0]); p=y*w+x
        o=np.lexsort((q,p)); p,q,t=p[o],q[o],t[o]; last=np.r_[p[1:]!=p[:-1],True]; p,q,t=p[last],q[last],t[last]; g=q>best[p]; best[p[g]]=q[g]; who[p[g]]=src[t[g]]; s=e
    with np.errstate(divide='ignore'): return (1/best).reshape(h,w),who.reshape(h,w)
def visible(E,N,D,who,M,f,cx,cy,k=1.,most=1500,rng=None):
    """Edge points that the camera really sees as an edge: in the picture, not hidden, and with a step in depth or a change of face direction across them.
    D, who may be drawn k times smaller than the picture. Returns world points and world directions."""
    h,w=D.shape; C=E['X']@M[:3,:3].T+M[:3,3]; z=-C[:,2]; ok=z>.4; eye=-M[:3,:3].T@M[:3,3]; toeye=eye-E['X']
    f1=(E['n1']*toeye).sum(1)>0; f2=(E['n2']*toeye).sum(1)>0; border=np.isnan(E['n2'][:,0]); outline=(f1!=f2)&~border
    ok&=(E['sharp']&(f1|f2|border))|outline; i=np.flatnonzero(ok); C,z=C[i],z[i]; u=C[:,0]/z*f+cx; v=-C[:,1]/z*f+cy
    Tc=E['T'][i]@M[:3,:3].T; tu=Tc[:,0]/z+C[:,0]*Tc[:,2]/z**2; tv=-Tc[:,1]/z-C[:,1]*Tc[:,2]/z**2; L=np.hypot(tu,tv)+1e-12; nu,nv=-tv/L,tu/L
    m=3/k; inside=(u>4)&(u<w*k-4)&(v>4)&(v<h*k-4)&(L*z>.25); i,z,u,v,nu,nv=[a[inside] for a in(i,z,u,v,nu,nv)]
    at=lambda a,b:(np.clip((b/k).astype(int),0,h-1),np.clip((a/k).astype(int),0,w-1))
    r=2.0*k if k>1 else 2.; A=at(u+nu*r,v+nv*r); B=at(u-nu*r,v-nv*r); O=at(u,v); da,db,do=D[A],D[B],D[O]; near=np.minimum(np.minimum(da,db),do); tol=.02*z+.05
    seen=z<near+tol; step=np.abs(np.where(np.isinf(da),1e3,da)-np.where(np.isinf(db),1e3,db))>.03*z+.15; na=N[who[A]]; nb=N[who[B]]; bend=(who[A]>=0)&(who[B]>=0)&((na*nb).sum(1)<np.cos(np.radians(25)))
    i=i[seen&(step|bend)]; strong=step[seen&(step|bend)]
    if len(i)>most: i=np.sort((rng or np.random.default_rng(0)).choice(i,most,False))
    return E['X'][i],E['T'][i]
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
