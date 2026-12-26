from cm import CM; import cv2,numpy as np,json,sys
M=CM(); DY=1.33
def photo(k,w,**kw):
    r=M.C[k]; W0,H0=M.SZ[k]; f=r[6]*max(W0,H0); cx,cy=W0/2,H0/2+r[8]*max(W0,H0); im=cv2.imread(f'ph2/{k:03d}.jpg'); s=w/W0; h=round(H0*s)
    im=cv2.undistort(im,np.array([[f,0,cx],[0,f,cy],[0,0,1.]]),np.array([r[7],0,0,0.])); cv2.imwrite(f'www/u{k}.jpg',cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA))
    R=np.diag([1.,-1,-1])@cv2.Rodrigues(r[:3])[0]; c=M.cen(k)-[0,DY,0]; V=np.eye(4); V[:3,:3]=R; V[:3,3]=-R@c
    return dict(w=w,h=h,k=[f*s,cx*s,cy*s],view=V.T.ravel().tolist(),sun=[.45,.75,.5],photo=f'u{k}.jpg',**kw)
if __name__=='__main__':
    json.dump([photo(int(k),1000,opacity=float(sys.argv[1]),min=.5) for k in sys.argv[2:]],open('views.json','w'))
