"""south_crop.py id out x0 y0 x1 y1 [x0 y0 x1 y1 ...]: parts of the photo at 1280 wide, enlarged, with a pixel ruler"""
import sys,json,cv2,numpy as np
from south_refine import SM
id,out=sys.argv[1:3]; q=[float(v) for v in sys.argv[3:]]; p=json.load(open(SM+f'poses/{id}.json',encoding='utf8')); im=cv2.imread(SM+p['photo']); k=im.shape[1]/1280; L=[]
for i in range(0,len(q),4):
    a=q[i:i+4]; c=im[int(a[1]*k):int(a[3]*k),int(a[0]*k):int(a[2]*k)]; s=900/max(a[2]-a[0],a[3]-a[1]); c=cv2.resize(c,(int((a[2]-a[0])*s),int((a[3]-a[1])*s)),interpolation=cv2.INTER_CUBIC)
    st=10 if a[2]-a[0]<200 else 20
    for x in range(int(a[0]//st+1)*st,int(a[2]),st): X=int((x-a[0])*s); cv2.line(c,(X,0),(X,c.shape[0]),(255,255,0),1) if x%(st*5)==0 else cv2.line(c,(X,0),(X,8),(0,255,255),1); cv2.putText(c,str(x),(X+2,18),0,.4,(0,0,255),1) if x%(st*5)==0 else 0
    for y in range(int(a[1]//st+1)*st,int(a[3]),st): Y=int((y-a[1])*s); cv2.line(c,(0,Y),(c.shape[1],Y),(255,255,0),1) if y%(st*5)==0 else cv2.line(c,(0,Y),(8,Y),(0,255,255),1); cv2.putText(c,str(y),(2,Y-2),0,.4,(0,0,255),1) if y%(st*5)==0 else 0
    L.append(c)
H=max(c.shape[0] for c in L); cv2.imwrite(out,np.hstack([np.vstack([c,np.zeros((H-c.shape[0],c.shape[1],3),np.uint8)]) for c in L]))
