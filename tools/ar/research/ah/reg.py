import numpy as np,cv2,sqlite3,pickle,time,sys
from multiprocessing import Pool
from scipy.optimize import least_squares
S=1.445; FL=-.04
def read(db):
    c=sqlite3.connect(db); O={}
    for i,name,cam in c.execute('select image_id,name,camera_id from images'):
        kr,kc,kb=c.execute('select rows,cols,data from keypoints where image_id=?',(i,)).fetchone(); dr,dc,dd=c.execute('select rows,cols,data from descriptors where image_id=?',(i,)).fetchone(); w,h,p=c.execute('select width,height,params from cameras where camera_id=?',(cam,)).fetchone()
        O[int(name[:3])]=dict(k=np.frombuffer(kb,np.float32).reshape(kr,kc)[:,:2],d=np.frombuffer(dd,np.uint8).reshape(dr,-1),w=w,h=h,f=np.frombuffer(p,float)[0])
    return O
def init(p):
    global X3,D3,FM; cv2.setNumThreads(1); X3,D3=pickle.load(open(p,'rb')); FM=cv2.FlannBasedMatcher(dict(algorithm=1,trees=6),dict(checks=160)); FM.add([D3]); FM.train()
def one(a):
    k,q=a; d=q['d'].astype(np.float32); pool={}; best=None; side=max(q['w'],q['h'])
    for m in FM.knnMatch(d,k=7):
        p=X3[m[0].trainIdx]; o=next((n for n in m[1:] if np.linalg.norm(X3[n.trainIdx]-p)>.25),None); far=o.distance if o else m[-1].distance
        if m[0].distance<.82*far: pool[m[0].queryIdx]=(p,m[0].distance)
    if len(pool)<15: return k,None
    allq=np.array(list(pool)); allX=np.array([pool[i][0] for i in allq]); sets=[(allq,allX)]
    for qi,X in sets[:6]:
        U=np.float64(q['k'][qi])
        for f in sorted(np.geomspace(.55,3.4,16)*side,key=lambda f:abs(np.log(f/q['f']))):
            K=np.array([[f,0,q['w']/2],[0,f,q['h']/2],[0,0,1.]])
            try: ok,r,t,i=cv2.solvePnPRansac(np.float64(X),U,K,None,iterationsCount=600,reprojectionError=side*.004,confidence=.999,flags=cv2.SOLVEPNP_SQPNP)
            except cv2.error: continue
            if ok and i is not None and (best is None or len(i)>best[0]): best=(len(i),f,r,t)
    if best is None or best[0]<14: return k,None
    _,f,r,t=best; p=np.r_[r.ravel(),t.ravel(),f,0.]; U=np.float64(q['k'][allq])
    pr=lambda p,X:cv2.projectPoints(np.float64(X),p[:3],p[3:6],np.array([[p[6],0,q['w']/2],[0,p[6],q['h']/2],[0,0,1.]]),np.array([p[7],0,0,0.]))[0][:,0]
    for lim in (.006,.004,.0025,.002):
        e=np.linalg.norm(pr(p,allX)-U,axis=1); m=e<side*lim
        if m.sum()<14: return k,None
        x=np.r_[np.ones(6),p[6]/10,.1]; p=least_squares(lambda p:np.r_[(pr(p,allX[m])-U[m]).ravel(),p[7]*side*.05],p,x_scale=x,loss='soft_l1',f_scale=side*.0007).x
    e=np.linalg.norm(pr(p,allX)-U,axis=1); m=e<side*.002
    if m.sum()<20: return k,None
    Rm=cv2.Rodrigues(p[:3])[0]; return k,dict(f=p[6],cx=q['w']/2,cy=q['h']/2,r=p[7],R=Rm,c=-Rm.T@p[3:6],w=q['w'],h=q['h'],uv=U[m],Z=(allX[m]@Rm.T+p[3:6])[:,2],n=int(m.sum()),err=float(np.median(e[m])/side*1600))
if __name__=='__main__':
    from meas import M
    t=time.time(); m=M(); A=read('db.db'); X=[];D=[]; id={int(i.name[:3]):i.image_id for i in m.R.images.values()}; back={v:k for k,v in id.items()}
    for p in m.R.points3D.values():
        if p.track.length()<3 or p.error>1.6: continue
        Y=(m.to(p.xyz)+[0,FL,0])*S; ds=np.array([A[back[e.image_id]]['d'][e.point2D_idx] for e in p.track.elements],np.float32); keep=[0]
        for i in range(1,len(ds)):
            if len(keep)<5 and np.linalg.norm(ds[keep]-ds[i],axis=1).min()>110: keep.append(i)
        X+=[Y]*len(keep); D.append(ds[keep])
    pickle.dump((np.array(X),np.concatenate(D)),open('regmap.pkl','wb')); print('index',len(X),flush=True); Q=read('db2.db')
    with Pool(6,init,('regmap.pkl',)) as P: O=dict(P.map(one,list(Q.items()),chunksize=2))
    G={k:v for k,v in O.items() if v}; pickle.dump(G,open('reg.pkl','wb')); print(len(G),'of',len(O),round(time.time()-t),'s'); print({k:(v['n'],round(v['err'],1),v['c'].round(0).astype(int).tolist(),round(v['f']/max(v['w'],v['h']),2),round(v['r'],2)) for k,v in sorted(G.items())}); print('missed',[k for k,v in O.items() if not v])
