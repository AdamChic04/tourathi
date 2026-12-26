import sys; sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import build_treasury as t,cv2,numpy as np
ph,pic,sh=t.main(); x0,y0,x1,y1=t.FRAME
pa=cv2.cvtColor(cv2.imdecode(np.fromfile(t.IN/'paint.webp',np.uint8),1),4)[y0:y1,x0:x1]; pa=cv2.resize(pa,ph.shape[1::-1])
c=np.kron((np.indices((9,7)).sum(0)%2),np.ones((200,200)))[:1660,:1320,None]; m=np.where(c>0,pa,ph).astype(np.uint8)
p=pic.copy(); cv2.polylines(p,[np.rint((np.array(sh)-(x0,y0))*2).astype(int)],True,(0,255,0),3)
cv2.imwrite(sys.argv[1],cv2.cvtColor(cv2.resize(np.hstack([m,p]),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),4))
