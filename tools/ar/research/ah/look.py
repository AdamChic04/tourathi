import sys,cv2,numpy as np
from meas import M
m=M(); X=np.array(eval(sys.argv[1]),float); half=float(sys.argv[2]); R=[]
for k in map(int,sys.argv[3:]):
    im=cv2.imread(f'ph/{k:03d}.jpg'); u,v=m.px(k,X); d=np.linalg.norm(m.cam(k)-X); h=int(m.I[k].camera.params[0]/d*half); u,v=int(u),int(v); f=np.zeros((2*h,2*h,3),np.uint8)
    y0,x0=max(0,v-h),max(0,u-h); c=im[y0:v+h,x0:u+h]
    if c.size: f[y0-v+h:y0-v+h+c.shape[0],x0-u+h:x0-u+h+c.shape[1]]=c
    f=cv2.resize(f,(560,560),interpolation=cv2.INTER_AREA if h>280 else cv2.INTER_CUBIC); cv2.putText(f,str(k),(5,22),0,.8,(0,0,255),2); R.append(f)
while len(R)%3: R.append(R[0]*0)
cv2.imwrite('look.png',np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]))
