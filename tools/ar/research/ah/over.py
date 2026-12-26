from jviews import *
from meas import M
import cv2
S=1.445; FL=-.04
m=M()
def photo(k,w,**kw):
    i=m.I[k]; f,cx,cy,r=i.camera.params; im=cv2.imread(f'ph/{k:03d}.jpg'); s=w/im.shape[1]; h=round(im.shape[0]*s)
    im=cv2.undistort(im,np.array([[f,0,cx],[0,f,cy],[0,0,1.]]),np.array([r,0,0,0.])); cv2.imwrite(f'www/u{k}.jpg',cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA))
    W=i.cam_from_world().matrix(); Rm=W[:,:3]@m.A.T; sc=1/(m.k*S)          # model metres -> camera, scaled so depth is metric
    c=(m.cam(k)+[0,FL,0])*S; Rg=np.diag([1,-1,-1])@Rm; V=np.eye(4); V[:3,:3]=Rg; V[:3,3]=-Rg@c
    return dict(w=w,h=h,k=[f*s,cx*s,cy*s],view=V.T.ravel().tolist(),sun=[.45,.75,.5],photo=f'u{k}.jpg',**kw)
if __name__=='__main__':
    import sys; ks=[int(a) for a in sys.argv[2:]]; o=float(sys.argv[1]); json.dump([photo(k,760,opacity=o,min=.5) for k in ks],open('views.json','w'))
