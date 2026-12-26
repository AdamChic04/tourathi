import pycolmap,numpy as np,cv2
from meas import M
m=M(); S=1.445; G=[p for p in m.R.points3D.values() if p.track.length()>=3 and p.error<1.5]; q=np.array([m.to(p.xyz) for p in G])*S; C=np.array([p.color for p in G]); q[:,1]-=.04*S
np.savez('cloud.npz',G=q,C=C); W=np.zeros((1500,1000,3),np.uint8); z=22
at=lambda x,zz:(int(500+x*z),int(380+zz*z))
for p,c in zip(q,C):
    h=p[1]; col=(255,120,60) if h<-2.4 else (80,255,80) if h<-.2 else (60,200,255) if h<1.3 else (150,150,150); u=at(p[0],p[2])
    if 0<=u[0]<1000 and 0<=u[1]<1500: cv2.circle(W,u,1,col,-1)
for x in (-12.03,-7.32,-2.61,2.61,7.32,12.03):
    for zz in (0,-4.71,-9.6): cv2.circle(W,at(x,zz),16,(90,90,200),1)
for x in range(-20,21,5): cv2.line(W,at(x,-17),at(x,50),(50,50,50),1); cv2.putText(W,str(x),(at(x,0)[0],12),0,.4,(255,255,255),1)
for zz in range(-15,50,5): cv2.line(W,at(-22,zz),at(22,zz),(50,50,50),1); cv2.putText(W,str(zz),(3,at(0,zz)[1]),0,.4,(255,255,255),1)
cv2.imwrite('plan1.png',W)
W=np.zeros((1300,1000,3),np.uint8); at=lambda x,zz:(int(500+x*z),int(1250+zz*z))
for p,c in zip(q,C):
    h=p[1]; col=(255,120,60) if h<-2.4 else (80,255,80) if h<-.2 else (60,200,255) if h<1.3 else (150,150,150); u=at(p[0],p[2])
    if 0<=u[0]<1000 and 0<=u[1]<1300: cv2.circle(W,u,1,col,-1)
for x in range(-20,21,5): cv2.line(W,at(x,-56),at(x,2),(50,50,50),1); cv2.putText(W,str(x),(at(x,0)[0],12),0,.4,(255,255,255),1)
for zz in range(-55,5,5): cv2.line(W,at(-22,zz),at(22,zz),(50,50,50),1); cv2.putText(W,str(zz),(3,at(0,zz)[1]),0,.4,(255,255,255),1)
cv2.imwrite('plan2.png',W)
