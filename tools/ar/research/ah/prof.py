import pycolmap,numpy as np,cv2
R=pycolmap.Reconstruction('sp/0'); T=np.load('top.npz'); A=T['A']; c=T['c']; s=float(T['s']); F=np.load('fit.npz') if 0 else None
p=np.load('fitp.npy'); 
rot=lambda w:cv2.Rodrigues(np.float64([w[0],0,w[1]]))[0]
G=[q for q in R.points3D.values() if q.track.length()>=3 and q.error<1.5]; P=np.array([q.xyz for q in G]); C=np.array([q.color for q in G])
q=((P@A.T-c)/s)@rot(p[:2]).T; X=p[4:].reshape(-1,2); d=X[3]-X[0]; yaw=np.arctan2(d[1],d[0]); Ry=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]])
o=(X[:4].mean(0)); D=2*p[2]; q=(q-[o[0],0,o[1]])@Ry.T/D; XX=(np.c_[X[:,0]-o[0],np.zeros(6),X[:,1]-o[1]]@Ry.T/D)[:,[0,2]]; print('axes (diameters)',XX.round(3).tolist())
np.savez('cloud0.npz',q=q,C=C,XX=XX)
W=np.zeros((1300,1500,3),np.uint8)
for i,k in enumerate('ABCDEF'):
    r=np.hypot(q[:,0]-XX[i,0],q[:,2]-XX[i,1]); m=(r<1.15)
    for a,b,col in zip(r[m],q[m,1],C[m]): cv2.circle(W,(int(20+i*245+a*200),int(1180-(b+1)*100)),1,tuple(int(v) for v in np.maximum(col[::-1],90)),-1)
    cv2.putText(W,k,(30+i*245,20),0,.7,(0,255,255),2)
for y in range(-2,12): cv2.putText(W,str(y),(0,int(1180-(y+1)*100)),0,.5,(0,255,0),1); cv2.line(W,(0,int(1180-(y+1)*100)),(1500,int(1180-(y+1)*100)),(0,60,0),1)
cv2.imwrite('prof.png',W)
