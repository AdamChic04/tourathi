# Gravity and facade direction from the building itself, unit scale = recess radius
import pycolmap,numpy as np
from scipy.optimize import least_squares
R=pycolmap.Reconstruction('sp/0'); T=np.load('top.npz'); A=T['A']; c=T['c']; s=float(T['s'])
P=np.array([p.xyz for p in R.points3D.values() if p.track.length()>=3 and p.error<1.5]); Q=(P@A.T-c)/s
S=420; X=(Q[:,0]*S+850)/1.047; Z=(Q[:,2]*S+420)/1.047; Y=Q[:,1]
box=lambda a,b,u,v,lo=-9,hi=9:(X>a)&(X<b)&(Z>u)&(Z<v)&(Y>lo)&(Y<hi)
arc=(np.abs(np.hypot((X-845),(Z-510))-255)<14)&(Z<470)
planes=[box(540,585,462,480),box(1102,1146,494,512),box(1318,1350,505,522)]; basin=box(560,1120,615,650)
print('arc',arc.sum(),'planes',[p.sum() for p in planes],'basin',basin.sum())
# unknowns: rotation (3 small), cylinder x,z,r ; planes z offsets; one common yaw
def rot(w): 
    import cv2; return cv2.Rodrigues(np.float64(w))[0]
def f(p):
    q=Q@rot(p[:3]).T; r=[np.hypot(q[arc,0]-p[3],q[arc,2]-p[4])-p[5]]
    for i,m in enumerate(planes): r.append(q[m,2]-p[6+i])
    r.append(q[basin,2]-p[9]); return np.concatenate([x/np.sqrt(len(x)/300) for x in r])
yaw=np.arctan2(1.055*(503-473),1.055*(1120-560)); p0=np.r_[0,yaw,0,0,.2,.64,.05,.1,.12,.5]
o=least_squares(f,p0,loss='soft_l1',f_scale=.004); p=o.x; print(p.round(4)); q=Q@rot(p[:3]).T
print('residual med arc',np.median(np.abs(np.hypot(q[arc,0]-p[3],q[arc,2]-p[4])-p[5])),[np.median(np.abs(q[m,2]-p[6+i])).round(4) for i,m in enumerate(planes)])
u=1/p[5]; A2=rot(p[:3])@A; o3=(rot(p[:3])@(c/1.0)); 
# frame: x centred on the recess, z=0 at mean of inner anta fronts, y=0 later; k scales to radius=1
zf=(p[6]+p[7])/2; Oq=np.array([p[3],0,zf]); o_world=A2.T@(o3+Oq*s)
np.savez('frame.npz',A=A2,o=o_world,k=1/(s*p[5])); G=((P-o_world)@A2.T)/(s*p[5]); np.savez('cloud.npz',G=G,C=np.array([p.color for p in R.points3D.values() if p.track.length()>=3 and p.error<1.5]))
print('antae z (radius units)',(p[6:9]-zf)/p[5],'basin',(p[9]-zf)/p[5],'arc centre z',(p[4]-zf)/p[5])
