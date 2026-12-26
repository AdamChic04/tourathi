import pickle,numpy as np,cv2,json,datetime as dt,math
from scipy.optimize import least_squares
c=pickle.load(open('allcams.pkl','rb'))[24]; q=np.load('cloud.npz')['G']; s=1280/1920
rv=cv2.Rodrigues(c['R'])[0].ravel(); t=-c['R']@c['c']; K=np.array([[c['f'],0,960],[0,c['f'],1440],[0,0,1.]])
X=np.array([(x+a,y,z) for x,z,top in ((-7.32,0,7.5),(-2.61,0,5),(2.61,0,13.4),(7.32,0,13.4),(12,0,13),(-12,0,13),(0,.6,18)) for a in(-.7,.7) for y in np.linspace(0,top,8)])
U=cv2.projectPoints(X,rv,t,K,np.array([c['r'],0,0,0.]))[0][:,0]*s
pr=lambda p:cv2.projectPoints(X,p[:3],p[3:6],np.array([[p[6],0,640],[0,p[6],960],[0,0,1.]]),None)[0][:,0]
o=least_squares(lambda p:(pr(p)-U).ravel(),np.r_[rv,t,c['f']*s],x_scale=np.r_[np.ones(6),100]); e=np.linalg.norm(pr(o.x)-U,axis=1); print('pinhole fit px',np.median(e).round(2),e.max().round(2))
R=np.diag([1,-1,-1])@cv2.Rodrigues(o.x[:3])[0]; cam=-cv2.Rodrigues(o.x[:3])[0].T@o.x[3:6]; V=np.eye(4); V[:3,:3]=R; V[:3,3]=-R@cam
at=lambda P:(cv2.projectPoints(np.array([P],float),o.x[:3],o.x[3:6],np.array([[o.x[6],0,640],[0,o.x[6],960],[0,0,1.]]),None)[0][0,0]).round(1).tolist()
print('focal',o.x[6].round(3),'cam',cam.round(5).tolist()); print('view',V.T.ravel().round(8).tolist()); print({n:at(p) for n,p in dict(A=(-7.32,.8,0),B=(-2.61,.8,0),C=(2.61,.8,0),D=(7.32,.8,0),Dfoot=(7.32,0,1.25),peak=(0,21.5,0),beam=(5,13.9,.7),steps=(0,-3.9,9)).items()})
from sun import sun
az,h=sun(dt.datetime(2019,7,19,6,10,50)); d=math.radians(75.4-az); print('sun',round(az),round(h),[round(math.cos(math.radians(h))*math.sin(d),4),round(math.sin(math.radians(h)),4),round(math.cos(math.radians(h))*math.cos(d),4)])
from scipy.optimize import brentq
print('axes at 1300',[at((x,brentq(lambda y:at((x,y,0))[1]-1300,0,8),0))[0] for x in(-7.32,-2.61,2.61,7.32)])
