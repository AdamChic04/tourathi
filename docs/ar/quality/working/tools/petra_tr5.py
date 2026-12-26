import sys,json,numpy as np,cv2
sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar'); import build_treasury as b
from scipy.optimize import least_squares
W=np.load('where.npy'); scan=b.Scan(); x0,y0,x1,y1=b.FRAME
ring=np.array(b.outline(scan),np.float32); yy,xx=np.mgrid[y0+4:y1:12,x0+4:x1:12]; yy,xx=yy.ravel(),xx.ravel()
ok=np.array([cv2.pointPolygonTest(ring,(float(a),float(c)),True)>6 for a,c in zip(xx,yy)]); xx,yy=xx[ok],yy[ok]
P=scan.world(xx,yy); T=W[yy-y0,xx-x0]/b.PHOTO_SCALE+b.PHOTO_BOX
view=np.array(json.loads((b.IN/'camera.json').read_text())).reshape(4,4).T
def proj(M,f,P):
    s=P@M[:3,:3].T+M[:3,3]; return np.c_[b.MIDDLE[0]-f*s[:,0]/s[:,2],b.MIDDLE[1]+f*s[:,1]/s[:,2]]
d=proj(view,b.FOCAL,P)-T; print('old camera, px of 1280:',np.percentile(np.hypot(*d.T)/2,[50,90,100]).round(1))
r0=cv2.Rodrigues(view[:3,:3])[0].ravel()
def M(v):
    m=np.eye(4); m[:3,:3]=cv2.Rodrigues(v[:3])[0]; m[:3,3]=v[3:6]; return m
s=least_squares(lambda v:(proj(M(v),np.exp(v[6]),P)-T).ravel(),np.r_[r0,view[:3,3],np.log(b.FOCAL)],loss='soft_l1',f_scale=6,x_scale=[.01,.01,.01,1,1,1,.01])
m=M(s.x); f=np.exp(s.x[6]); d=proj(m,f,P)-T; print('new camera:',np.percentile(np.hypot(*d.T)/2,[50,90,100]).round(1),'eye',(-m[:3,:3].T@m[:3,3]).round(2),'f1280',f/2, 'up',m[:3,:3]@[0,1,0])
# shape correction at fixed depth
def corr(m,f,P,T):
    ray=np.c_[(T[:,0]-b.MIDDLE[0])/f,(b.MIDDLE[1]-T[:,1])/f,-np.ones(len(T))]@m[:3,:3]; eye=-m[:3,:3].T@m[:3,3]
    return eye+ray*((P[:,2]-eye[2])/ray[:,2])[:,None]-P
for n,(mm,ff) in {'old':(view,b.FOCAL),'new':(m,f)}.items():
    c=corr(mm,ff,P,T); print(n,'metres moved',np.percentile(np.hypot(c[:,0],c[:,1]),[50,90,100]).round(2))
    for (u,v) in ((420,900),(520,900),(650,900),(760,900),(860,900),(930,900),(420,620),(930,620),(470,400),(900,400),(690,200),(690,600)):
        i=np.argmin(np.hypot(xx-u,yy-v)); print('  ',(u,v),P[i].round(1),c[i,:2].round(2),end='')
    print()
