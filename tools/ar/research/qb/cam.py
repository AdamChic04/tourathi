import pickle,numpy as np,cv2,json,datetime as dt,math,sys
sys.path.insert(0,'../ah')
from scipy.optimize import least_squares
c=pickle.load(open('allcams.pkl','rb'))[16]; s=1280/c['w']; H=round(c['h']*s); print('size',c['w'],c['h'],'H',H)
rv=cv2.Rodrigues(c['R'])[0].ravel(); t=-c['R']@c['c']; K=np.array([[c['f'],0,c['cx']],[0,c['f'],c['cy']],[0,0,1.]])
X=np.array([(x,y,z) for x in np.linspace(-13.9,13.9,9) for y in np.linspace(-1.4,14,6) for z in (0,-9.5)])
U=cv2.projectPoints(X,rv,t,K,np.array([c['r'],0,0,0.]))[0][:,0]*s
KK=lambda f:np.array([[f,0,640],[0,f,H/2],[0,0,1.]])
pr=lambda p,X=X:cv2.projectPoints(np.array(X,float),p[:3],p[3:6],KK(p[6]),None)[0][:,0]
o=least_squares(lambda p:(pr(p)-U).ravel(),np.r_[rv,t,c['f']*s],x_scale=np.r_[np.ones(6),100]); e=np.linalg.norm(pr(o.x)-U,axis=1); print('pinhole fit px',np.median(e).round(2),e.max().round(2))
Rm=cv2.Rodrigues(o.x[:3])[0]; cam=-Rm.T@o.x[3:6]; R=np.diag([1,-1,-1])@Rm; V=np.eye(4); V[:3,:3]=R; V[:3,3]=-R@cam
at=lambda *P:pr(o.x,[P])[0].round(1).tolist()
print('focal',o.x[6].round(3),'cam',cam.round(5).tolist()); print('view',V.T.ravel().round(8).tolist()); XS=(-8.57,-3.55,3.20,8.25)
print({n:at(*p) for n,p in dict(peak=(0,20.5,0),left=(-15.2,18,0),right=(15.2,18,0),foot4=(8.25,-1.45,.15),stairs=(0,-4.5,10.3),frieze=(0,15.8,0)).items()},'stumps',[at(x,.6,-.85) for x in XS])
from scipy.optimize import brentq
for row in (680,700): print('axes at',row,[at(x,brentq(lambda y:at(x,y,-.85)[1]-row,-3,8),-.85)[0] for x in XS])
from sun import sun
for h0 in (10,11):
    az,h=sun(dt.datetime(2021,11,10,h0,3,18)); d=math.radians(18.3-az); v=[math.cos(math.radians(h))*math.sin(d),math.sin(math.radians(h)),math.cos(math.radians(h))*math.cos(d)]; print('UTC',h0,'sun',round(az),round(h),np.round(v,4).tolist(),'light through the arch top lands on the stairs at',end=' ')
    # follow the ray from the arch crown down to the stairs
    P=np.array([0,13.8,-9.6]); k=next(k for k in np.arange(0,60,.05) if (P-np.array(v)*k)[1]<np.interp((P-np.array(v)*k)[2],[-9.55,-1.95,.05,4.08,10.33],[0,0,-1.45,-1.45,-4.55])); q=P-np.array(v)*k; print(q.round(1).tolist(),'pixel',at(*q))
