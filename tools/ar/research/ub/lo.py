import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'../ar/py'); sys.path.insert(0,'../qb')
import pickle,numpy as np,cv2,time,os,json
from fz import fuse,test,GS
import fz
from cm import CM
L=pickle.load(open('lift2.pkl','rb')); M=CM(); cen={k:M.cen(k)-[0,1.33,0] for k in M.C}
A={36:'G',37:'G',189:'C'}; path=lambda k:f'hi/{k:03d}.jpg' if os.path.exists(f'hi/{k:03d}.jpg') else f'ph/{k:03d}.jpg'
def fuse1(L,need,cap=5000,near=.30):
    """one group per direction; points seen in fewer photos allowed"""
    return fuse(L,cap,near,E) if need==3 else None
if __name__=='__main__':
    t=time.time(); fz.EDGES
    for nm,out in (('phone photos held out',[k for k in L if k not in A]),('Gunther held out',[36,37]),('Cridland held out',[189])):
        S={k:v for k,v in L.items() if k not in out}
        for need in (1,):
            refs=[]; 
            for lo,hi in ((-180,-25),(-25,12),(12,180)):
                X=[];D=[]
                for k,v in S.items():
                    a=np.degrees(np.arctan2(v['cam'][0],v['cam'][2]+8)); 
                    if lo<=a<hi: X.append(v['X']);D.append(v['D'])
                if X: X=np.concatenate(X);D=np.concatenate(D); refs.append((X.astype(np.float32),D.astype(np.float32)))
            r=test(refs,[(path(k),960,[M.C[k][6]]) for k in out],5)
            print(nm,[len(x) for x,_ in refs],[(k,x and (x['n'],round(float(np.linalg.norm(x['cam']-cen[k])),2))) for k,x in zip(out,r)],round(time.time()-t),flush=True)
