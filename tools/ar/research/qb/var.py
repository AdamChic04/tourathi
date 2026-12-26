from fz import *
def votes(a):
    k,=a; A=L[k]; v=np.zeros(len(A['X']),int); SS=A['X'].copy(); Cn=np.ones(len(v)); cv2.setNumThreads(1); m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=40)); 
    for b in L:
        if b==k or ang(k,b)>50: continue
        for g in F[b].knnMatch(A['D'].astype(np.float32),k=2):
            if len(g)==2 and g[0].distance<.85*g[1].distance:
                i,j=g[0].queryIdx,g[0].trainIdx
                if np.linalg.norm(A['X'][i]-L[b]['X'][j])<.30: v[i]+=1; SS[i]+=L[b]['X'][j]; Cn[i]+=1
    return k,v,SS/Cn[:,None]
def az(k): c=L[k]['cam']; return np.degrees(np.arctan2(c[0],c[2]+8))
def ang(a,b): return abs((az(a)-az(b)+180)%360-180)
def start(p='lift.pkl'):
    global L,F; L=pickle.load(open(p,'rb')); F={}
    for k in L: m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=4),dict(checks=40)); m.add([L[k]['D'].astype(np.float32)]); m.train(); F[k]=m
def group(V,edges,cap,need,skip=()):
    refs=[]
    for lo,hi in zip(edges,edges[1:]):
        X=[];D=[];v=[]
        for k,(vv,XX) in V.items():
            if k in skip or not lo<=((az(k)-edges[0])%360+edges[0])<hi: continue
            ok=vv+L[k]['v']>=need; X.append(XX[ok]); D.append(L[k]['D'][ok]); v.append(vv[ok])
        if not X: continue
        X,D,v=map(np.concatenate,(X,D,v)); o=np.argsort(-v,kind='stable'); X,D,v=X[o],D[o],v[o]; keep=[];cell={}
        for i in range(len(X)):
            same=cell.setdefault(tuple(np.round(X[i]/.25).astype(int)),[])
            if same and (np.linalg.norm(D[same].astype(np.float32)-D[i],axis=1)<170).any(): continue
            same.append(i); keep.append(i)
            if len(keep)>=cap: break
        if len(keep)>=60: refs.append((X[keep].astype(np.float32),D[keep].astype(np.float32)))
    return refs
if __name__=='__main__':
    t=time.time(); start()
    with Pool(6,start) as Q: V={k:(v,X) for k,v,X in Q.map(votes,[(k,) for k in L],chunksize=3)}
    pickle.dump(V,open('votes.pkl','wb')); print('votes',round(time.time()-t),flush=True)
    print('directions',sorted(round(float(az(k))) for k in L))
    for nm,e,cap,need in (('5 groups 3000 need2',[-180,-95,-62,-35,10,180],3000,2),('5 groups 5000 need1',[-180,-95,-62,-35,10,180],5000,1),('4 groups 5000 need2',[-180,-90,-50,-12,180],5000,2)):
        refs=group(V,e,cap,need); r=test(refs,[(f'ph/{i:03d}.jpg',960,GS) for i in UN],6); print(nm,[len(x) for x,_ in refs],'found',sum(x is not None for x in r),[(i,x['n'],x['cam'].round(0).tolist()) for i,x in zip(UN,r) if x],round(time.time()-t),'s',flush=True)
