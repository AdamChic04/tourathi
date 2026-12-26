import pickle,numpy as np,cv2
class CM:
    def __init__(s,f='ba7.pkl'):
        d=pickle.load(open(f,'rb')); s.C=d['C']; s.SZ=d['SZ']; s.Y=d['Y']; s.TR=d['TR']; s.names=d['names']
    def proj(s,k,X,scale=1.):
        X=np.asarray(X,float).reshape(-1,3); r=s.C[k]; S=max(s.SZ[k]); P=X@cv2.Rodrigues(r[:3])[0].T+r[3:6]; x=P[:,0]/P[:,2]; y=P[:,1]/P[:,2]; q=1+r[7]*(x*x+y*y); f=r[6]*S
        return np.c_[f*x*q+s.SZ[k][0]/2,f*y*q+s.SZ[k][1]/2+r[8]*S]*scale,P[:,2]
    def cen(s,k): r=s.C[k]; return -cv2.Rodrigues(r[:3])[0].T@r[3:6]
    def ray(s,k,u):
        r=s.C[k]; S=max(s.SZ[k]); K=np.array([[r[6]*S,0,s.SZ[k][0]/2],[0,r[6]*S,s.SZ[k][1]/2+r[8]*S],[0,0,1]]); n=cv2.undistortPoints(np.array([[u]],float),K,np.array([r[7],0,0,0.]))[0,0]; return cv2.Rodrigues(r[:3])[0].T@np.r_[n,1]
    def plane(s,k,u,axis,v): c=s.cen(k); d=s.ray(k,u); return c+d*((v-c[axis])/d[axis])
