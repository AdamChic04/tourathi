from meas import *
import cv2
m=M(); g=np.load('cloud.npz'); G=g['G']; zc=.104
rad=np.hypot(G[:,0],G[:,2]-zc); th=np.degrees(np.arctan2(G[:,0],-(G[:,2]-zc)))
for lo,hi in((-3,-1.2),(-1.2,0),(0,1.2),(1.2,3)):
    for a in range(-90,91,20):
        k=(np.abs(th-a)<8)&(G[:,1]>lo)&(G[:,1]<hi)&(np.abs(rad-1)<.06)
        if k.sum()>15: print((lo,hi),a,k.sum(),np.median(rad[k]).round(3),end=' | ')
    print()
print('heights pct',np.percentile(G[np.abs(rad-1)<.08][:,1],[1,50,99]).round(2))
def sample(k,Y):
    i=m.I[k]; im=cv2.imread(f'ph/{k:03d}.jpg'); X=(Y.reshape(-1,3)/m.k)@m.A+m.o; W=i.cam_from_world().matrix(); C=X@W[:,:3].T+W[:,3]; uv=C[:,:2]/C[:,2:]; f,cx,cy,kk=i.camera.params; r=(uv**2).sum(1); uv=uv*(1+kk*r)[:,None]*f+[cx,cy]
    uv=uv.reshape(Y.shape[0],Y.shape[1],2).astype(np.float32); return cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_LINEAR)
PX=420 # pixels per R
ys=np.arange(1.5,-1.6,-1/PX); an=np.radians(np.arange(-92,92,np.degrees(1/PX)))
def unrolled(k,rr): 
    a,y=np.meshgrid(an,ys); return sample(k,np.dstack([rr*np.sin(a),y,zc-rr*np.cos(a)]))
def ruler(im,x0,dx,lab):
    for v in np.arange(-3,3.01,.1):
        yy=int((ys[0]-v)*PX); 
        if 0<=yy<im.shape[0]: cv2.line(im,(0,yy),(im.shape[1],yy),(0,255,255) if abs(v*2-round(v*2))<1e-6 else (120,160,160),1); cv2.putText(im,f'{v:.1f}',(2,yy-2),0,.45,(0,0,255),1)
    for v in lab:
        xx=int((v-x0)*dx); cv2.line(im,(xx,0),(xx,im.shape[0]),(255,255,0),1); cv2.putText(im,f'{v:g}',(xx+2,14),0,.45,(0,0,255),1)
    return im
if __name__=='__main__':
    for k in(17,30):
        im=unrolled(k,1.0); cv2.imwrite(f'un{k}.jpg',ruler(im,-92,PX*np.pi/180,range(-90,91,10)))
