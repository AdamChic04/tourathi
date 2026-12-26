from meas import *
import cv2
m=M(); T=[]
def crop(k,Y,half,w=520,st=None):
    i=cv2.imread(f'ph/{k:03d}.jpg'); u=m.px(k,Y); x0,y0=int(u[0]-half),int(u[1]-half); x0=max(0,min(i.shape[1]-2*half,x0)); y0=max(0,min(i.shape[0]-2*half,y0)); c=i[y0:y0+2*half,x0:x0+2*half]; s=w/(2*half); c=cv2.resize(c,(w,w),interpolation=cv2.INTER_CUBIC); st=st or (20 if half<110 else 50)
    for v in range((x0//st+1)*st,x0+2*half,st): cv2.line(c,(int((v-x0)*s),0),(int((v-x0)*s),7),(0,0,255),2); cv2.putText(c,str(v),(int((v-x0)*s)-14,20),0,.42,(0,0,255),1)
    for v in range((y0//st+1)*st,y0+2*half,st): cv2.line(c,(0,int((v-y0)*s)),(7,int((v-y0)*s)),(0,0,255),2); cv2.putText(c,str(v),(9,int((v-y0)*s)+4),0,.42,(0,0,255),1)
    cv2.putText(c,f'#{k}',(w-80,w-12),0,.8,(255,0,255),2); return c
if __name__=='__main__':
    rows=[]
    for Y,L in((np.array([1.08,-1.15,1.9]),((23,110),(68,110),(51,230),(3,200))),(np.array([-1.08,-1.15,1.9]),((23,110),(68,110),(51,230),(3,200)))): rows.append(np.hstack([crop(k,Y,h,470) for k,h in L]))
    cv2.imwrite('cr.jpg',np.vstack(rows))
