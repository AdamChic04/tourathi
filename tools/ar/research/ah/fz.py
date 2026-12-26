import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../ar/py')
import json,cv2,numpy as np,time,pickle,os
from multiprocessing import Pool
from rec import detect,photo,Map
EDGES=[-180,-125,-75,-45,-20,10,45,90,135,180]
def fuse(L,cap=2600,near=.30,edges=EDGES):
    ks=sorted(L); fl={}
    for k in ks: m=cv2.FlannBasedMatcher(); m.add([L[k]['D'].astype(np.float32)]); m.train(); fl[k]=m
    out=[]
    for a in ks:
        A=L[a]; votes=np.zeros(len(A['X']),int); S=A['X'].copy(); C=np.ones(len(votes))
        for b in ks:
            if a==b: continue
            for g in fl[b].knnMatch(A['D'].astype(np.float32),k=2):
                if len(g)==2 and g[0].distance<.85*g[1].distance:
                    i,j=g[0].queryIdx,g[0].trainIdx
                    if np.linalg.norm(A['X'][i]-L[b]['X'][j])<near: votes[i]+=1; S[i]+=L[b]['X'][j]; C[i]+=1
        ok=votes+A['v']>=3; out.append(dict(X=(S/C[:,None])[ok],D=A['D'][ok],v=votes[ok],az=np.degrees(np.arctan2(A['cam'][0],A['cam'][2]+4))))
    refs=[]
    for lo,hi in zip(edges,edges[1:]):
        G=[o for o in out if lo<=o['az']<hi]
        if not G: continue
        X,D,v=(np.concatenate([o[q] for o in G]) for q in 'XDv'); o=np.argsort(-v,kind='stable'); X,D,v=X[o],D[o],v[o]; keep=[]; cell={}
        for i in range(len(X)):
            same=cell.setdefault(tuple(np.round(X[i]/.25).astype(int)),[])
            if any(np.linalg.norm(D[i].astype(float)-D[j])<170 for j in same): continue
            same.append(i); keep.append(i)
            if len(keep)>=cap: break
        if len(keep)>=30: refs.append((X[keep].astype(np.float32),D[keep].astype(np.float32)))
    return refs
def one(a):
    f,side,foc=a; im=photo(f,side); u,d=detect(im); b=MM.locate(u,d,im.shape,foc); return b and dict(n=b['n'],err=b['err'],cam=b['cam'],R=b['R'],f=b['f'])
def init(p): global MM; cv2.setNumThreads(1); MM=Map(pickle.load(open(p,'rb')))
def test(refs,jobs,n=5):
    p=f'tmp{os.getpid()}.pkl'; pickle.dump(refs,open(p,'wb'))
    with Pool(n,init,(p,)) as Q: r=Q.map(one,jobs,chunksize=2)
    os.remove(p); return r
GS=list(np.geomspace(.55,3,14)); UN=[145,159,167,178,186,189,201,202,208,209,211,213,215,216,267,268,269,276,282,294,301,307]
if __name__=='__main__':
    t=time.time(); L=pickle.load(open('lift.pkl','rb')); refs=fuse(L,cap=int(sys.argv[1]) if len(sys.argv)>1 else 2600); print('refs',[len(x) for x,_ in refs],round(time.time()-t),'s',flush=True); pickle.dump(refs,open('refs.pkl','wb'))
    r=test(refs,[(f'ph/{i:03d}.jpg',960,GS) for i in UN],6); print('unseen photographers',sum(x is not None for x in r),'of',len(UN),round(time.time()-t),'s')
    for i,x in zip(UN,r): print(i,x and (x['n'],round(x['err'],1),x['cam'].round(1).tolist(),round(x['f'],2)))
