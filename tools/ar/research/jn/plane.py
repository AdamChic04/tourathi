from unroll import *
# straight elevations: antae front z=0, wing wall, basin front
def flat(k,z,x0,x1,y0,y1,out,px=330):
    X,Y=np.meshgrid(np.arange(x0,x1,1/px),np.arange(y1,y0,-1/px)); im=sample(k,np.dstack([X,Y,np.full(X.shape,z)]))
    for v in np.arange(-4,4.01,.1):
        yy=int((y1-v)*px); xx=int((v-x0)*px); c=(0,255,255) if abs(v*2-round(v*2))<1e-6 else (120,160,160)
        if 0<=yy<im.shape[0]: cv2.line(im,(0,yy),(im.shape[1],yy),c,1); cv2.putText(im,f'{v:.1f}',(2,yy-2),0,.4,(0,0,255),1)
        if 0<=xx<im.shape[1]: cv2.line(im,(xx,0),(xx,im.shape[0]),c,1); cv2.putText(im,f'{v:.1f}',(xx+2,12),0,.4,(0,0,255),1)
    cv2.imwrite(out,im)
flat(30,0,-2.35,2.35,-1.0,1.5,'an30.jpg'); flat(51,0,-2.2,2.35,-1.5,1.5,'an51.jpg'); flat(23,2.0,-2.5,2.5,-1.6,1.9,'po23.jpg')
