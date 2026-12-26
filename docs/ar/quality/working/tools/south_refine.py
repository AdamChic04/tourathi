"""south_refine.py <id> [reach px] [--f] [--write]: solves the camera again on the edges of the measured parts (6 numbers, focal length with --f)."""
import sys,json; sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import numpy as np,cv2,photo_edges as pe
SM='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/'
def photo(p): return cv2.resize(cv2.imread(SM+p['photo']),(1280,round(p['height'])),interpolation=cv2.INTER_AREA)
def rays(M,f,h,X,T):
    C=X@M[:3,:3].T+M[:3,3]; z=-C[:,2]; u=C[:,0]/z*f+640; v=-C[:,1]/z*f+h/2; D=T@M[:3,:3].T
    return u,v,np.arctan2(D[:,0]*z+C[:,0]*D[:,2],D[:,1]*z+C[:,1]*D[:,2])%np.pi,z
def move(M,q,c):          # small turn about the camera, small shift, in camera axes
    R=cv2.Rodrigues(np.array(q[:3],float))[0]; T=np.eye(4); T[:3,:3]=R; T[:3,3]=q[3:6]; return T@M
def seen(id,M,f,h,mask=None,most=6000):
    V,F,N=pe.glb(id); D,w=pe.raster(V,F,M,f/2,320,h/4,640,int(h)//2)
    X,T=pe.visible(pe.edges(V,F,N,step=.04,most=200000),N,D,w,M,f,640,h/2,k=2.,most=60000)
    if mask is not None: k=mask(X); X,T=X[k],T[k]
    if len(X)>most: k=np.random.default_rng(0).choice(len(X),most,False); X,T=X[k],T[k]
    return X,T
def match(m,M,f,h,X,T,r):
    u,v,a,z=rays(M,f,h,X,T); nx,ny=np.cos(a),np.sin(a); b=np.minimum((a/np.pi*pe.BINS).astype(int),pe.BINS-1); best=np.full(len(X),np.nan)
    for s in sorted(np.arange(-r,r+.1,.5),key=abs):
        x=u+s*nx; y=v+s*ny; i=(x>=0)&(y>=0)&(x<m.w)&(y<m.h)&np.isnan(best)&(z>.3); j=np.flatnonzero(i); on=m.dt[b[j],y[j].astype(int),x[j].astype(int)]<.6; best[j[on]]=s
    return best,nx,ny,z
def solve(id,p,reach=12,free_f=False,mask=None,rounds=14,log=True,cut=2.):
    h=round(p['height']); M=np.array(p['view'],float).reshape(4,4).T; f=float(p['focal']); im=photo(p); m=pe.Maps(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32))
    for k in range(rounds):
        X,T=seen(id,M,f,h,mask); r=max(3,reach*(.82**k)); d,nx,ny,z=match(m,M,f,h,X,T,r); g=~np.isnan(d)
        if log and k in(0,rounds-1): print('round',k,'edge points',len(X),'matched',round(g.mean(),2),'median px',round(float(np.nanmedian(abs(d))),2))
        for _ in range(3):
            u0,v0,_,_=rays(M,f,h,X[g],T[g]); J=[]
            for i,e in enumerate((1e-5,)*3+(1e-4,)*3+((1e-4,) if free_f else ())):
                q=np.zeros(6); f2=f
                if i<6: q[i]=e
                else: f2=f*(1+e)
                u,v,_,_=rays(move(M,q,None),f2,h,X[g],T[g]); J.append(((u-u0)*nx[g]+(v-v0)*ny[g])/e)
            J=np.array(J).T; w=1/(1+(d[g]/cut)**2)
            A=(J*w[:,None]).T@J; A[np.diag_indices(len(A))]*=1+1e-4; st=np.linalg.solve(A,(J*w[:,None]).T@d[g]); M=move(M,st[:6],None); f*=1+(st[6] if free_f else 0); break
    return M,f
def report(id,p,M,f,mask=None,r=20):
    h=round(p['height']); im=photo(p); m=pe.Maps(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)); X,T=seen(id,M,f,h,mask); d,_,_,z=match(m,M,f,h,X,T,r); g=~np.isnan(d); return float(np.median(abs(d[g]))),float((abs(d)<3).mean()),float(np.median(abs(d[g])*z[g]/f))
def write(p,M,f,note=None):
    p=dict(p); p['view']=[round(float(x),8) for x in M.T.ravel()]; c=-M[:3,:3].T@M[:3,3]; p['camera']=[round(float(x),5) for x in c]+list(p['camera'][3:] if False else []); p['focal']=round(float(f),3)
    if note: p['check']=note
    json.dump(p,open(SM+f"poses/{p['id']}.json",'w',encoding='utf8'),indent=1,ensure_ascii=False)
def draw(id,p,M,f,out,crop=None,s=2):
    h=round(p['height']); a=cv2.resize(photo(p),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); X,T=seen(id,M,f,h,most=60000); u,v,_,z=rays(M,f,h,X,T)
    for x,y in zip((u*s).astype(int),(v*s).astype(int)):
        if 0<=x<a.shape[1]-1 and 0<=y<a.shape[0]-1: a[y:y+2,x:x+2]=(0,0,255)
    if crop: x0,y0,x1,y1=[int(c*s) for c in crop]; a=a[y0:y1,x0:x1]
    k=min(1,1500/a.shape[1],1000/a.shape[0]); cv2.imwrite(out,cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
if __name__=='__main__':
    id=sys.argv[1]; reach=float(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2][0]!='-' else 12; p=json.load(open(SM+f'poses/{id}.json',encoding='utf8')); M0=np.array(p['view'],float).reshape(4,4).T
    print('before',[round(x,3) for x in report(id,p,M0,p['focal'])]); M,f=solve(id,p,reach,'--f' in sys.argv); print('after',[round(x,3) for x in report(id,p,M,f)],'camera',np.round(-M[:3,:3].T@M[:3,3],3),'focal',round(f,1),'was',p['camera'][:3],p['focal'])
    draw(id,p,M,f,SM+f'../qa/match/fit_new/{id}_r.jpg')
    if '--write' in sys.argv: write(p,M,f)
