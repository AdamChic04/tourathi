"""Lay the real CC0 photograph into the frame of the Treasury's picture. Usage: petra_tr1.py <photo> <outdir>"""
import json,struct,sys,numpy as np,cv2
from pathlib import Path
Q=Path(__file__).parent
b=(Q/'treasury_model.orig.glb').read_bytes(); n=struct.unpack_from('<I',b,12)[0]; d=json.loads(b[20:20+n]); B=b[28+n:]
v=[np.frombuffer(B,'<f4',a['count']*(3 if a['type']=='VEC3' else 2),d['bufferViews'][a['bufferView']]['byteOffset']) for a in d['accessors'][:2]]
P=v[0].reshape(-1,3).astype(float);U=v[1].reshape(-1,2).astype(float)*[1535,1024]
X=np.c_[P,np.ones(len(P))]; A=[]
for x,u in zip(X[::6],U[::6]): A+=[np.r_[x,0*x,-u[0]*x],np.r_[0*x,x,-u[1]*x]]
M=np.linalg.svd(np.array(A))[2][-1].reshape(3,4)
C=np.linalg.svd(M)[2][-1]; C=C[:3]/C[3]
W,H=1535,1024
gi=np.rint((U[:,0]-U[:,0].min())/4.4973).astype(int); gj=np.rint((U[:,1]-U[:,1].min())/4.49784).astype(int)
Z=np.full((169,129),np.nan); Z[gj,gi]=P[:,2]
from scipy import ndimage as nd
bad=np.isnan(Z); idx=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); F=Z[tuple(idx)]
S=F.copy()
for _ in range(400): S=np.where(bad,nd.uniform_filter(S,3,mode='nearest'),Z)
x0,y0=U.min(0)
def world(px,py):
    """points in the picture -> points on the scan"""
    z=nd.map_coordinates(S,[(np.asarray(py)-y0)/4.49784,(np.asarray(px)-x0)/4.4973],order=1,mode='nearest')
    r=np.linalg.solve(M[:,:3],np.array([np.ravel(px),np.ravel(py),np.ones(np.size(px))])).T
    r*=np.sign(r[:,2:]*(-1)) if False else 1
    t=(z.ravel()-C[2])/r[:,2]; return C+r*t[:,None]
if __name__=='__main__':
    tex=cv2.imread(str(Q/'treasury_texture.orig.png')); ph=cv2.imdecode(np.fromfile(sys.argv[1],np.uint8),1)
    k=2560/ph.shape[1]; ph=cv2.resize(ph,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); out=Path(sys.argv[2])
    g=lambda i:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(i,6))
    s=cv2.SIFT_create(12000,contrastThreshold=.02); big=cv2.resize(tex,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC)
    a,da=s.detectAndCompute(g(big),None); c,dc=s.detectAndCompute(g(ph),None)
    m=[p for p,q in cv2.BFMatcher().knnMatch(da,dc,k=2) if p.distance<.8*q.distance]
    t=np.array([a[i.queryIdx].pt for i in m])/1.5; q=np.array([c[i.trainIdx].pt for i in m]); print('matches',len(m))
    ok=(t[:,0]>x0)&(t[:,0]<955)&(t[:,1]>y0)&(t[:,1]<918); t,q=t[ok],q[ok]; w=world(t[:,0],t[:,1])
    best=None
    for f in np.linspace(1200,4000,29):
        K=np.array([[f,0,ph.shape[1]/2],[0,f,ph.shape[0]/2],[0,0,1.]])
        r=cv2.solvePnPRansac(w,q,K,None,reprojectionError=14,iterationsCount=3000,flags=cv2.SOLVEPNP_EPNP)
        if r[0] and (best is None or len(r[3])>best[0]): best=(len(r[3]),f,r)
    print('inliers',best[0],'of',len(q),'f',best[1])
    i=best[2][3].ravel(); K=np.array([[best[1],0,ph.shape[1]/2],[0,best[1],ph.shape[0]/2],[0,0,1.]])
    e,K,D,R,T=cv2.calibrateCamera([w[i].astype(np.float32)],[q[i].astype(np.float32)],ph.shape[1::-1],K,None,flags=cv2.CALIB_USE_INTRINSIC_GUESS|cv2.CALIB_FIX_PRINCIPAL_POINT|cv2.CALIB_FIX_ASPECT_RATIO|cv2.CALIB_ZERO_TANGENT_DIST|cv2.CALIB_FIX_K2|cv2.CALIB_FIX_K3)
    p=cv2.projectPoints(w[i],R[0],T[0],K,D)[0][:,0]; er=np.linalg.norm(p-q[i],axis=1); print('rms',e,'median',np.median(er),'f',K[0,0]); Rm=cv2.Rodrigues(R[0])[0]; print('camera',(-Rm.T@T[0]).ravel())
    # leftover by height on the building: is any part of the scan too tall?
    for lo in range(-18,20,4):
        s_=(w[i][:,1]>=lo)&(w[i][:,1]<lo+4)
        if s_.sum()>5: print(lo,s_.sum(),np.median((p-q[i])[s_],0).round(1))
    yy,xx=np.mgrid[0:H,0:W].astype(float); box=np.s_[130:960,340:1000]
    pw=world(xx[box],yy[box]); pp=cv2.projectPoints(pw,R[0],T[0],K,D)[0][:,0].reshape(830,660,2).astype(np.float32)
    im=cv2.remap(ph,pp[...,0],pp[...,1],cv2.INTER_AREA if False else cv2.INTER_LINEAR)
    cv2.imwrite(str(out/'warp.png'),im); cv2.imwrite(str(out/'tex.png'),tex[box]); np.save(out/'map.npy',pp); cv2.imwrite(str(out/'photo.png'),ph)
    cv2.imwrite(str(out/'side.jpg'),np.hstack([tex[box],im,cv2.addWeighted(tex[box],.5,im,.5,0)]))
