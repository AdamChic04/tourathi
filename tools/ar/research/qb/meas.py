import pycolmap,numpy as np,sys,json
class M:
    def __init__(s,p='sp/0'):
        s.R=pycolmap.Reconstruction(p); s.I={int(i.name[:3]):i for i in s.R.images.values() if i.has_pose}; s.T=np.eye(4); s.k=1
        try: d=np.load('frame.npz'); s.A=d['A']; s.o=d['o']; s.k=float(d['k'])
        except FileNotFoundError: s.A=np.eye(3); s.o=np.zeros(3)
    def tri(s,obs):
        """obs {photo:(x,y)} -> point in the monument frame and worst reprojection error"""
        rows=[];C=[]
        for k,(x,y) in obs.items():
            i=s.I[k]; c=i.camera; n=c.cam_from_img(np.array([x,y],float)); P=i.cam_from_world().matrix(); rows+= [n[0]*P[2]-P[0], n[1]*P[2]-P[1]]
        X=np.linalg.svd(np.array(rows))[2][-1]; X=X[:3]/X[3]
        for _ in range(8):
            J=[];r=[]
            for k,(x,y) in obs.items():
                i=s.I[k]; f=lambda X:np.array(i.camera.img_from_cam(i.cam_from_world()*X)); e=f(X)-np.array([x,y]); h=1e-4; J.append(np.array([(f(X+d)-f(X-d))/(2*h) for d in np.eye(3)*h]).T); r.append(e)
            X=X-np.linalg.lstsq(np.vstack(J),np.concatenate(r),rcond=None)[0]
        return s.to(X),max(np.linalg.norm(e) for e in r)
    def to(s,X): return ((np.asarray(X)-s.o)@s.A.T)*s.k
    def back(s,Y): return (np.asarray(Y)/s.k)@s.A+s.o
    def px(s,k,Y):
        i=s.I[k]; return np.array(i.camera.img_from_cam(i.cam_from_world()*s.back(Y)))
    def cam(s,k): return s.to(s.I[k].projection_center())
