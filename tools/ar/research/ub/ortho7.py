import sys,cv2,numpy as np
from cm7 import CM
M=CM(); PX=30
def ortho(k,axis,v,a0,a1,y0,y1,name,px=PX):
    W=int((a1-a0)*px); H=int((y1-y0)*px); g=np.stack(np.meshgrid(a0+(np.arange(W)+.5)/px,y1-(np.arange(H)+.5)/px),-1).reshape(-1,2)
    X=np.zeros((len(g),3)); X[:,1]=g[:,1]; X[:,axis]=v; X[:,2-axis]=g[:,0]; u,z=M.proj(k,X); im=cv2.imread(f'ph2/{k:03d}.jpg'); o=cv2.remap(im,u[:,0].reshape(H,W).astype(np.float32),u[:,1].reshape(H,W).astype(np.float32),1)
    for a in range(int(np.ceil(a0)),int(a1)+1): cv2.line(o,(int((a-a0)*px),0),(int((a-a0)*px),H),(0,255,255) if a%5==0 else (0,160,0),1); a%5==0 and cv2.putText(o,str(a),(int((a-a0)*px)+3,14),0,.5,(0,255,255),1)
    for b in range(int(np.ceil(y0)),int(y1)+1): cv2.line(o,(0,int((y1-b)*px)),(W,int((y1-b)*px)),(0,255,255) if b%5==0 else (0,160,0),1); cv2.putText(o,str(b),(3,int((y1-b)*px)-2),0,.45,(0,255,255),1)
    cv2.imwrite(name,o); return o
if __name__=='__main__':
    A=ortho(37,2,0,-29,0,0,16,'o1.jpg'); B=ortho(59,2,0,-29,0,0,16,'o2.jpg'); cv2.imwrite('oA.jpg',np.vstack([A,B]))
    A=ortho(145,2,0,-1,29,-1,11,'o3.jpg'); B=ortho(36,2,0,-1,29,-1,11,'o4.jpg'); cv2.imwrite('oB.jpg',np.vstack([A,B]))
    A=ortho(37,2,18.95,-14,1,-1,9,'o5.jpg'); B=ortho(145,2,18.95,-14,1,-1,9,'o6.jpg'); C=ortho(59,0,-13,0,20,-1,9,'o7.jpg'); D=ortho(145,0,-.3,0,20,-1,9,'o8.jpg'); cv2.imwrite('oC.jpg',np.vstack([np.hstack([A,B,np.zeros((300,300,3),np.uint8)]),np.hstack([C,D])]))
