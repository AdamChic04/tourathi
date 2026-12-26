"""Pure numpy pieces for edge_refine.py: GLB reader, z-buffer rasteriser (depth + normal), sharp model edges and their visibility.
Only parts that stand today (evidence 255, and the surviving platform 40) are used: the camera cannot see the rest."""
import json,os,struct
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); BASE=os.path.join(HERE,'..','base','assets','ar')
def glb(id,keep=(255,40)):
    b=open(f'{BASE}/{id}/model.glb','rb').read(); n,=struct.unpack('<I',b[12:16]); d=json.loads(b[20:20+n]); base=28+n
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
