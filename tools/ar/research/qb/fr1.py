import pycolmap,numpy as np,cv2
R=pycolmap.Reconstruction('sp/0'); print(R.num_reg_images(),R.num_points3D(),round(R.compute_mean_reprojection_error(),2),sorted(int(i.name[:3]) for i in R.images.values() if i.has_pose))
G=[p for p in R.points3D.values() if p.track.length()>=3 and p.error<1.5]; P=np.array([p.xyz for p in G]); C=np.array([p.color for p in G]); print(len(P))
# up: cameras are held level, so their x axes span the horizontal
X=np.array([i.cam_from_world().rotation.matrix()[0] for i in R.images.values() if i.has_pose]); w=np.linalg.svd(X)[2][-1]
Y=np.array([-i.cam_from_world().rotation.matrix()[1] for i in R.images.values() if i.has_pose]).mean(0); up=w*np.sign(w@Y)
c=np.median(P,0); d=np.linalg.norm(P-c,axis=1); s=np.median(d)
e1=np.cross(up,[1,0,0.3]); e1/=np.linalg.norm(e1); e3=np.cross(e1,up); A=np.array([e1,up,e3]); q=(P-c)@A.T/s
# wall direction from the strongest repeated plan orientation
b=None
for a in np.radians(np.arange(0,90,.25)):
    u=q[:,0]*np.cos(a)+q[:,2]*np.sin(a); v=-q[:,0]*np.sin(a)+q[:,2]*np.cos(a); m=d<2.5*s; h=sum((np.histogram(t[m],bins=np.arange(-3,3,.01))[0].astype(float)**2).sum() for t in (u,v))
    if b is None or h>b[0]: b=(h,a)
a=b[1]; print('turn',np.degrees(a)); Ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); A=Ry@A; q=(P-c)@A.T/s
np.savez('top.npz',A=A,c=c,s=s); W=np.zeros((1100,1400,3),np.uint8); z=230
cam=np.array([i.projection_center() for i in R.images.values() if i.has_pose]); cq=(cam-c)@A.T/s
yy=np.clip((q[:,1]-np.percentile(q[:,1],3))/(np.percentile(q[:,1],97)-np.percentile(q[:,1],3)),0,1)
for p,h in zip(q,yy):
    x,y=int(700+p[0]*z),int(550+p[2]*z)
    if 0<=x<1400 and 0<=y<1100: W[y,x]=cv2.applyColorMap(np.uint8([[h*255]]),2)[0,0]
for p,i in zip(cq,[i for i in R.images.values() if i.has_pose]):
    x,y=int(700+p[0]*z),int(550+p[2]*z)
    if 0<=x<1400 and 0<=y<1100: cv2.circle(W,(x,y),3,(255,255,255),-1); cv2.putText(W,str(int(i.name[:3])),(x+4,y),0,.4,(255,255,255),1)
cv2.imwrite('top.png',W); np.save('q.npy',q)
