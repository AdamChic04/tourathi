import pycolmap,numpy as np,cv2
from scipy.optimize import least_squares
R=pycolmap.Reconstruction('sp/0'); T=np.load('top.npz'); A=T['A']; c=T['c']; s=float(T['s'])
P=np.array([p.xyz for p in R.points3D.values() if p.track.length()>=3 and p.error<1.5]); Q=(P@A.T-c)/s
px=lambda u,v:((u*1.0468-850)/420,(v*1.0468-420)/420)
seed=dict(A=(485,372),B=(627,374),C=(783,382),D=(926,386),E=(490,223),F=(928,243)); r0=.053
rot=lambda w:cv2.Rodrigues(np.float64([w[0],0,w[1]]))[0]
# shaft points: ring around each seed, above the bases
sel={}
for k,(u,v) in seed.items():
    x,z=px(u,v); d=np.hypot(Q[:,0]-x,Q[:,2]-z); y=Q[:,1]; low=np.percentile(y[d<.09],2) if (d<.09).any() else 0
    sel[k]=(x,z,d<.075)
yb=(500-1880*1.0468+1500)/420   # just above the bases in the drawing
yt=(500-1530*1.0468+1500)/420
print('shaft y range',yb,yt)
ks=list(seed); H=yt-yb
def f(p):
    q=Q@rot(p[:2]).T; r=[]
    for i,k in enumerate(ks):
        m=M[k]; t=np.clip((q[m,1]-yb)/H,0,1.1); r.append((np.hypot(q[m,0]-p[4+2*i],q[m,2]-p[5+2*i])-(p[2]-p[3]*t**1.5))/np.sqrt(m.sum()/200))
    return np.concatenate(r)
M={k:sel[k][2]&(Q[:,1]>yb+.01)&(Q[:,1]<yt) for k in ks}; print({k:int(m.sum()) for k,m in M.items()})
p=np.r_[0,0,r0,.005,np.concatenate([sel[k][:2] for k in ks])]
for it in range(3):
    o=least_squares(f,p,loss='soft_l1',f_scale=.002); p=o.x; q=Q@rot(p[:2]).T
    M={k:(np.abs(np.hypot(q[:,0]-p[4+2*i],q[:,2]-p[5+2*i])-p[2]+.003)<.012)&(q[:,1]>yb+.01)&(q[:,1]<yt) for i,k in enumerate(ks)}
X={k:p[4+2*i:6+2*i] for i,k in enumerate(ks)}; print('tilt deg',np.degrees(p[:2]).round(2),'foot radius',p[2].round(4),'taper',p[3].round(4),{k:int(m.sum()) for k,m in M.items()})
g=lambda a,b:np.linalg.norm(X[a]-X[b])
print({a+b:round(float(g(a,b)/(2*p[2])),3) for a,b in ('AB','BC','CD','AE','DF','AD','EF')},'in foot diameters'); print('E,F behind row: along',{k:v.round(4) for k,v in X.items()})
np.save("fitp.npy",p); d=X['D']-X['A']; yaw=np.arctan2(d[1],d[0]); print('yaw',np.degrees(yaw)); print('straightness B,C off the A-D line')
np.savez('fit.npz',p=p,yaw=yaw,X=np.array([X[k] for k in ks]))
