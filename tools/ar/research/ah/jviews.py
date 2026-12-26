import numpy as np,json,sys
def look(eye,at,f,w,h,**k):
    eye,at=np.array(eye,float),np.array(at,float); z=eye-at; z/=np.linalg.norm(z); x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); V=np.eye(4); V[:3,:3]=[x,y,z]; V[:3,3]=-V[:3,:3]@eye
    return dict(w=w,h=h,k=[f,w/2,h/2],view=V.T.ravel().tolist(),sun=[.45,.75,.5],**k)
