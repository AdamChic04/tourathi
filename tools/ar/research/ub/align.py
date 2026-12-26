import pycolmap,numpy as np,cv2
from picks import get,PLAN
R=pycolmap.Reconstruction('sp2/0'); I={int(i.name[:3]):i for i in R.images.values() if i.has_pose}
for k,i in I.items(): print(k,i.camera.width,i.camera.height,i.camera.params.round(3))
X={}
for n,d in get().items():
    d={k:v for k,v in d.items() if k in I}
    if len(d)<2: continue
    A=[]
    for k,(x,y) in d.items():
        p=I[k].camera.cam_from_img(np.array([x,y],float)); P=I[k].cam_from_world().matrix(); A+=[p[0]*P[2]-P[0],p[1]*P[2]-P[1]]
    v=np.linalg.svd(np.array(A))[2][-1]; v=v[:3]/v[3]; e=[np.linalg.norm(np.array(I[k].camera.img_from_cam(I[k].cam_from_world()*v))-u) for k,u in d.items()]; X[n]=v; print(n,np.round(e,1))
ref=np.linalg.norm(X['ledN']-X['ledSE'])
for a,b,t in(('ledSE','ledN',4.4),('ledSE','NEtop',55.5),('gateTL','gateTR',.92),('gateTL','NEbot',13.2),('ledN','gateTL',38.0),('chNEtop','NEtop',34.0),('ledSE','chNEtop',33.3)): print(a,b,'model',round(np.linalg.norm(X[a]-X[b])/ref*4.4,2),'plan',t)
