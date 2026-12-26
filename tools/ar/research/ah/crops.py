import sys,cv2,numpy as np
from meas import M
m=M(); print({k:m.cam(k).round(1).tolist() for k in sorted(m.I)})
pts=dict(Cb=(1.805,.4,.9),Ct=(1.805,9.4,.7),Db=(5.064,.4,.9),Dt=(5.064,9.4,.7))
R=[]
for k in [int(a) for a in sys.argv[1:]]:
    im=cv2.imread(f'ph/{k:03d}.jpg'); row=[]
    for n,X in pts.items():
        u,v=m.px(k,X); a=m.px(k,np.array(X)+[0,1,0]); h=int(abs(a[1]-v)*1.5); u,v=int(u),int(v); c=im[max(0,v-h):v+h,max(0,u-h):u+h]
        if c.size==0 or h<10: row.append(np.zeros((480,480,3),np.uint8)); continue
        z=480/(2*h); c=cv2.resize(c,(int(c.shape[1]*z),int(c.shape[0]*z)),interpolation=cv2.INTER_CUBIC); f=np.zeros((480,480,3),np.uint8); f[:c.shape[0],:c.shape[1]]=c[:480,:480]; cv2.putText(f,f'{k} {n} x0={max(0,u-h)} y0={max(0,v-h)} z={z:.2f}',(4,16),0,.5,(0,0,255),1); row.append(f)
    R.append(np.hstack(row))
cv2.imwrite('crops.png',np.vstack(R))
