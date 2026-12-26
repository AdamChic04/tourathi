import numpy as np,cv2
T=np.load('top.npz'); A=T['A']; c=T['c']; s=float(T['s']); p=np.load('fitp.npy'); rot=lambda w:cv2.Rodrigues(np.float64([w[0],0,w[1]]))[0]
X=p[4:].reshape(-1,2); d=X[3]-X[0]; yaw=np.arctan2(d[1],d[0]); Ry=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]])
o=X[:4].mean(0); D=2*p[2]; A2=Ry@rot(p[:2])@A   # ((P@A.T-c)/s@r.T-[o])@Ry.T/D
off=rot(p[:2])@(c/s)+np.array([o[0],0,o[1]]); np.savez('frame.npz',A=A2,o=A2.T@(Ry@off)*s,k=1/(s*D))
