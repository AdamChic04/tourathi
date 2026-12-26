import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../ar/py'); sys.path.insert(0,'../qb')
import pickle,numpy as np,cv2,time,os,glob,random
from fz import test,GS
from cm import CM
G={'gate':[36,183,184,185],'north':[98,139],'front':[145,146,186,187],'south':[37,59,140,141],'tower':[189]}
A={36:'Gunther',37:'Gunther',189:'Cridland'}; path=lambda k:f'hi/{k:03d}.jpg' if os.path.exists(f'hi/{k:03d}.jpg') else f'ph/{k:03d}.jpg'
def refs(L,cap=5000):
    out=[]
    for g in G.values():
        ks=[k for k in g if k in L]
        if not ks: continue
        X=np.concatenate([L[k]['X'] for k in ks]); D=np.concatenate([L[k]['D'] for k in ks]); v=np.concatenate([L[k]['v'] for k in ks]); o=np.argsort(-v,kind='stable'); X,D=X[o],D[o]; keep=[];cell={}
        for i in range(len(X)):
            s=cell.setdefault(tuple(np.round(X[i]/.25).astype(int)),[])
            if s and (np.linalg.norm(D[s].astype(np.float32)-D[i],axis=1)<170).any(): continue
            s.append(i); keep.append(i)
            if len(keep)>=cap: break
        out.append((X[keep].astype(np.float32),D[keep].astype(np.float32)))
    return out
if __name__=='__main__':
    t=time.time(); L=pickle.load(open('lift2.pkl','rb')); M=CM(); cen={k:M.cen(k)-[0,1.33,0] for k in M.C}
    say=lambda out,r:[(k,x and (x['n'],round(float(np.linalg.norm(x['cam']-cen[k])),2))) for k,x in zip(out,r)]
    for nm,out in (('phone photographer held out',[k for k in L if k not in A]),('Gunther held out',[36,37]),('Cridland held out',[189])):
        print(nm,say(out,test(refs({k:v for k,v in L.items() if k not in out}),[(path(k),960,[M.C[k][6]]) for k in out],5)),flush=True)
    one=[]
    for k in L: one+=test(refs({q:v for q,v in L.items() if q!=k}),[(path(k),960,[M.C[k][6]])],1)
    print('single photo held out',say(list(L),one),round(time.time()-t),flush=True)
    R=refs(L); pickle.dump(R,open('refs.pkl','wb')); print('groups',[len(x) for x,_ in R])
    ex=[0,45,50,82,97,181,191]; print('extra photos',[(k,x and (x['n'],x['cam'].round(0).tolist())) for k,x in zip(ex,test(R,[(path(k),960,GS) for k in ex],5))],round(time.time()-t),flush=True)
