# 3D position for each app-style feature: from the solved map's own points near it, or from the measured columns
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../ar/py')
import numpy as np,cv2,pickle,time
from multiprocessing import Pool
from scipy.spatial import cKDTree
from lm import cams,feats,S,FL
COL=[(-7.32,0,7.65),(-2.61,0,5.1),(2.61,0,13.3),(7.32,0,13.3),(-7.3,-4.86,2.95),(7.26,-4.71,11.4)]
def shaft(c,d):
    """distance along rays from c to the standing shafts"""
    best=np.full(len(d),np.inf)
    for x,z,top in COL:
        ox,oz=c[0]-x,c[2]-z; a=d[:,0]**2+d[:,2]**2; b=ox*d[:,0]+oz*d[:,2]; r=.70; q=b*b-a*(ox*ox+oz*oz-r*r); t=np.where(q>0,(-b-np.sqrt(np.maximum(q,0)))/a,np.inf); y=c[1]+t*d[:,1]; edge=q/np.maximum(a,1e-9)/r**2
        ok=(q>0)&(t>0)&(y>1.4)&(y<np.minimum(top,11.6)-.1)&(edge>.08); best=np.where(ok&(t<best),t,best)
    return best
def job(a):
    k,c,uv,Z=a; _,F=feats((k,c,1100)); d=np.c_[F['n'],np.ones(len(F['n']))]@c['R']                    # depth along camera axis = 1 per unit
    s=1100/max(c['w'],c['h']); T=cKDTree(uv*s); dd,ii=T.query(F['u'],k=4,distance_upper_bound=16); t=np.full(len(d),np.nan); q=np.zeros(len(d),int)
    for i in range(len(d)):
        g=ii[i][np.isfinite(dd[i])]
        if len(g)and dd[i][0]<2.2: t[i]=Z[g[0]]; q[i]=3; continue
        if len(g)>=3:
            z=Z[g]; m=np.median(z)
            if np.ptp(z)<.022*m: w=1/(dd[i][:len(g)]+1); t[i]=(z*w).sum()/w.sum(); q[i]=1
    n=np.linalg.norm(d,axis=1); h=shaft(c['c'],d/n[:,None])/n; use=(q<3)&np.isfinite(h)&(np.isnan(t)|(np.abs(t-h)<1.2)); t[use]=h[use]; q[use]=2
    X=c['c']+d*t[:,None]; ok=np.isfinite(t)&(np.abs(X[:,0])<16)&(X[:,1]>-4.6)&(X[:,1]<16)&(X[:,2]>-45)&(X[:,2]<22)
    return k,dict(X=X[ok],D=F['d'][ok].astype(np.uint8),v=q[ok],cam=c['c'])
if __name__=='__main__':
    from meas import M
    t=time.time(); C=cams(); m=M(); J=[]
    for k,i in m.I.items():
        uv=[];X=[]
        for p in i.points2D:
            if p.has_point3D():
                P=m.R.points3D[p.point3D_id]
                if P.track.length()>=3 and P.error<1.6: uv.append(p.xy); X.append(P.xyz)
        Y=(m.to(np.array(X))+[0,FL,0])*S; J.append((k,C[k],np.array(uv),(Y-C[k]['c'])@C[k]['R'][2]))
    G=pickle.load(open('reg.pkl','rb')); G={k:v for k,v in G.items() if v['n']>=45 and -6<v['c'][1]<9}
    for k,v in G.items(): J.append((k,v,v['uv'],v['Z']))
    allc={**C,**G}; pickle.dump(allc,open('allcams.pkl','wb'))
    with Pool(6) as Q: L=dict(Q.map(job,J,chunksize=2))
    L={k:v for k,v in L.items() if len(v['X'])>=40}; pickle.dump(L,open('lift.pkl','wb')); print(len(L),{k:(len(v['X']),int((v['v']==2).sum())) for k,v in sorted(L.items())},round(time.time()-t),'s')
