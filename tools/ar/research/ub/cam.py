import numpy as np,cv2,sys
from scipy.optimize import least_squares,brentq
from cm import CM
M=CM(); k=int(sys.argv[1]); W,H0=M.SZ[k]; s=1280/W; H=round(H0*s); D=np.array([0,1.33,0]); print('size',W,H0,'H',H)
X=np.array([(x,y,z) for x in np.linspace(-27.75,27.75,14) for y in np.linspace(0,13,6) for z in (0,-24)]+[(x,y,19) for x in(-13.2,-6,-.25) for y in(1,3,5)]); U=M.proj(k,X+D)[0]*s; ok=(U[:,0]>0)&(U[:,0]<1280); X,U=X[ok],U[ok]
r=M.C[k]; Rm=cv2.Rodrigues(np.array(r[:3],float))[0]; c=M.cen(k)-D
pr=lambda p,X=X:cv2.projectPoints(np.array(X,float),p[:3],p[3:6],np.array([[p[6],0,640],[0,p[6],H/2],[0,0,1.]]),None)[0][:,0]
o=least_squares(lambda p:(pr(p)-U).ravel(),np.r_[r[:3],-Rm@c,r[6]*1280],x_scale=np.r_[np.ones(6)*.1,100],loss='soft_l1'); e=np.linalg.norm(pr(o.x)-U,axis=1); print('pinhole fit px',np.median(e).round(2),np.percentile(e,90).round(2),e.max().round(2))
Rm=cv2.Rodrigues(o.x[:3])[0]; cam=-Rm.T@o.x[3:6]; R=np.diag([1,-1,-1])@Rm; V=np.eye(4); V[:3,:3]=R; V[:3,3]=-R@cam
print('focal',o.x[6].round(3),'cam',cam.round(5).tolist()); print('view',V.T.ravel().round(8).tolist())
print([pr(o.x,[P])[0].round(1).tolist() for P in ((-23.35,.8,0),(-.25,.65,19),(14.19,.1,0),(27.75,-.13,0),(-25.5,14.1,0),(-23.35,8,0),(-.25,4,19),(27.75,5,0))])
