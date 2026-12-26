import json,numpy as np
def look(eye,to,w=760,h=560,f=.9,**kw):
    e,t=np.array(eye,float),np.array(to,float); z=e-t; z/=np.linalg.norm(z); x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x)
    V=np.eye(4); V[:3,:3]=[x,y,z]; V[:3,3]=-V[:3,:3]@e
    return dict(w=w,h=h,k=[f*w,w/2,h/2],view=V.T.ravel().tolist(),sun=[.45,.75,.5],**kw)
if __name__=='__main__':
    json.dump([look((0,1,48),(0,6,0)),look((30,3,34),(0,6,-6)),look((-22,4,14),(-4,9,-6)),look((40,22,-50),(0,4,-18)),look((-3,0,9),(1,9,-10),f=.6),look((9,14,12),(6,14,0))],open('views.json','w'))
