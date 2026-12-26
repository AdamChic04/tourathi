"""False alarms of edge_refine: the model of one monument is searched in pictures of other places. Whatever is accepted here is wrong by definition.
python -X utf8 er_neg.py [pictures per monument] [processes] -> cache/neg.json"""
import sys,json,time,numpy as np,pickle
from edge_refine import *
def neg(a):
    p,others,seed=a; cv2.setNumThreads(1); rng=np.random.default_rng(seed); m=CAT[p['id']]; V,F,N=glb(p['id']); E=edges(V,F,N); pv=pivot(m); M=p['V']; eye=-M[:3,:3].T@M[:3,3]; out=[]
    for im,f,cx,cy,name in others:
        mp=Maps(im)
        for mode in('wide','mark'):
            L=None; box=np.r_[np.radians(3.3),1.05,1.05,1.05]
            if mode=='mark':
                if not m['calibration'].get('landmarks'): continue
                L=marking(m,eye,rng)
                if np.sqrt((L[0]**2).sum())>np.radians(4) or np.hypot(*np.sqrt((L**2).sum(1))[[1,3]])>.8: continue
                box=np.maximum(2.5*np.sqrt((L**2).sum(1)),[.003,.02,.02,.02])
            r=refine(mp,Pose(M,pv,f,cx,cy),box,V,F,N,E,rng,L=L)
            if r: out.append(dict(id=p['id'],other=name,mode=mode,**{k:r[k] for k in('s','rival','z','spread')},end=[99,99,99]))
    return out
if __name__=='__main__':
    from multiprocessing import Pool
    P=chosen(); rng=np.random.default_rng(8); first={}
    for p in P: first.setdefault(p['id'],p)
    J=[]
    for i,(id,p) in enumerate(first.items()):
        o=[q for q in P if q['id']!=id]; J.append((p,[(*shrunk(o[j]),o[j]['id']+':'+o[j]['key']) for j in rng.choice(len(o),int(sys.argv[1]),False)],i))
    t=time.time()
    with Pool(int(sys.argv[2])) as Q: R=sum(Q.imap(neg,J),[])
    json.dump(R,open(HERE+'/cache/neg.json','w')); print(len(R),round(time.time()-t),'s')
