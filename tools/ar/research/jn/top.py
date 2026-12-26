import pycolmap,numpy as np,cv2,sys,json
R=pycolmap.Reconstruction(sys.argv[1] if len(sys.argv)>1 else 'sp/0'); I=[i for i in R.images.values() if i.has_pose]
r=np.array([i.cam_from_world().rotation.matrix()[0] for i in I]); u=np.linalg.svd(r)[2][-1]
dn=np.mean([i.cam_from_world().rotation.matrix()[1] for i in I],0); u=u if u@dn<0 else -u
P=np.array([p.xyz for p in R.points3D.values() if p.track.length()>=3 and p.error<1.5]); C=np.array([p.color for p in R.points3D.values() if p.track.length()>=3 and p.error<1.5])
f=np.mean([i.cam_from_world().rotation.matrix()[2] for i in I],0); f-=u*(f@u); f/=np.linalg.norm(f); x=np.cross(f,u); A=np.array([x,u,-f])
Q=P@A.T; c=np.median(Q,0); Q-=c; s=np.percentile(np.abs(Q[:,0]),95); Q/=s
cam=np.array([i.projection_center() for i in I])@A.T; cam=(cam-c)/s
np.savez('top.npz',A=A,c=c,s=s,Q=Q,C=C,cam=cam,k=[int(i.name[:3]) for i in I]); print(len(P),'pts',len(I),'cams')
W=np.zeros((1500,1700,3),np.uint8); S=420
for q,col in zip(Q,C):
    a=int(850+q[0]*S),int(420+q[2]*S)
    if 0<=a[0]<1700 and 0<=a[1]<1500: W[a[1],a[0]]=np.maximum(col[::-1],90)
for k,q in zip([int(i.name[:3]) for i in I],cam):
    a=int(850+q[0]*S),int(420+q[2]*S); cv2.circle(W,a,4,(0,0,255),-1); cv2.putText(W,str(k),(a[0]+5,a[1]),0,.45,(0,255,255),1)
F=np.zeros((900,1700,3),np.uint8)
for q,col in zip(Q,C):
    a=int(850+q[0]*S),int(500-q[1]*S)
    if 0<=a[0]<1700 and 0<=a[1]<900: F[a[1],a[0]]=np.maximum(col[::-1],90)
cv2.imwrite('top.jpg',np.vstack([W,F]))
