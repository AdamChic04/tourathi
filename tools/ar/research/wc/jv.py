import json,sys,numpy as np,cv2,shutil
from cams import cam,SZ,unpack,K
import pickle
def view(R,t):
    M=np.eye(4); M[:3,:3]=np.diag([1,-1,-1])@R; M[:3,3]=np.diag([1,-1,-1])@t; return M.T.ravel().tolist()
def look(eye,to,w,h,f,**o):
    c=cam(eye,to,53); return dict(w=w,h=h,k=[f,w/2,h/2],view=view(cv2.Rodrigues(c[:3])[0],c[3:6]),sun=o.pop('sun',[-.5,.62,.6]),**o)
def photo(k,s,**o):
    c=unpack(pickle.load(open('cams2.pkl','rb')))[0][K.index(k)]; w,h=int(SZ[k][0]*s),int(SZ[k][1]*s); shutil.copy(f'ph/{k:03d}.jpg',f'www/{k:03d}.jpg'); f=float(np.exp(c[6])*s)
    return dict(w=w,h=h,k=[f,w/2+c[7]*s,h/2+c[8]*s],view=view(cv2.Rodrigues(c[:3])[0],c[3:6]),sun=[-.5,.62,.6],photo=f'{k:03d}.jpg',**o)
V={'t':lambda:[photo(80,.47,min=.4),photo(193,.47,min=.4)],'u':lambda:[photo(53,.47,min=.4),photo(52,.47,min=.4)],'a':lambda:[look((4,1.7,26),(1,4,0),900,560,620),look((-34,9,26),(-3,3.5,-3),900,560,760),look((30,12,26),(3,3,-3),900,560,760),look((-9,2,-4.3),(12,3.5,-4.3),900,560,520)],
'b':lambda:[look((4,1.7,26),(1,4,0),900,560,620,min=.4),look((-34,9,26),(-3,3.5,-3),900,560,760,min=.4),look((-40,4,-4.3),(-10,5,-4.3),900,560,900),look((6,30,22),(1,0,-3),900,560,760,min=.4)],
'p':lambda:[photo(80,.47,opacity=.6,min=.9),photo(193,.47,opacity=.6,min=.9)],'q':lambda:[photo(901,.36,opacity=.6,min=.9),photo(900,.36,opacity=.6,min=.9)],'r':lambda:[photo(53,.47,opacity=.6,min=.9),photo(52,.47,opacity=.6,min=.9)],'s':lambda:[look((2,1.7,22),(1,4,0),900,560,620,min=.4),look((-9,2,-4.3),(12,3.5,-4.3),900,560,520)]}
json.dump(V[sys.argv[1]](),open('views.json','w'))
