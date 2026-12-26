import numpy as np,cv2,sys
from meas import M
def ortho(m,k,org,U,V,w,h,r):
    """photo k flattened on the plane org+u*U+v*V (v up), r px per metre"""
    i=m.I[k]; c=i.camera; f,cx,cy,rd=c.params; im=cv2.imread(f'ph1/{k:03d}.jpg')
    g=np.stack(np.meshgrid((np.arange(int(w*r))+.5)/r,h-(np.arange(int(h*r))+.5)/r),-1); X=np.array(org)+g[...,:1]*np.array(U)+g[...,1:]*np.array(V)
    P=i.cam_from_world().matrix(); Y=(X/m.k)@m.A+m.o; Q=Y@P[:,:3].T+P[:,3]; x,y=Q[...,0]/Q[...,2],Q[...,1]/Q[...,2]; rr=1+rd*(x*x+y*y); u=(f*x*rr+cx).astype(np.float32); v=(f*y*rr+cy).astype(np.float32); u[Q[...,2]<=0]=-1
    return cv2.remap(im,u,v,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
def grid(im,org_u,org_v,h,r,step=1,sgn=1):
    im=im.copy()
    for a in range(int(np.ceil(org_u)),int(org_u+im.shape[1]/r)+1):
        x=int((a-org_u)*r); cv2.line(im,(x,0),(x,im.shape[0]),(255,255,0) if a%5 else (0,255,0),1); cv2.putText(im,str(a*sgn),(x+2,12),0,.42,(0,0,255),1)
    for b in range(int(np.ceil(org_v)),int(org_v+h)+1):
        y=int((org_v+h-b)*r); cv2.line(im,(0,y),(im.shape[1],y),(255,255,0) if b%5 else (0,255,0),1); cv2.putText(im,str(b),(2,y-2),0,.42,(0,0,255),1)
    return im
