"""Camera of the Qasr al-Abd photograph worked out again from edges spread over the whole picture. usage: [k1] [write]"""
import json,sys,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
F='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/poses/amman-qasr-al-abd.json'
p=json.load(open(F));M=np.array(p['view']).reshape(4,4).T;H=p['height']
W=9.545;J,CL,PH,HE=-101.,-102.,-103.,-104. # heights left free: first joint, foot of the corner lintel, head of the porch, window heads
Z=[13.9,16.9,19.7,22.5,25.4,28.3,31.2]
# point: name, (x,y,z), (u,v), sigma px
P=[('NW joint',(W+.03,J,.03),(740,619),2),('pil joint',(8.595,J,.03),(661,626),2),('NE joint',(-W,J,.03),(127,684),3),('NE pil joint',(-8.595,J,.03),(137,684),3),
('SW joint',(W,J,-37.5),(1262,707),2.5),('NW lintel',(W,CL,0),(727,374),6),('NE lintel',(-W,CL,.05),(150,586),6),('porch head E',(-3.40,PH,-.0),(244,512),4),('SW lintel',(W,HE,-37.5),(1250,647),4),('NW cornice',(W,-105.,0),(731,206),3)]
for k,(n,s) in enumerate(zip([(1120,645),(1150,655),(1175,663),(1195,669),(1212,674),None,(1235,681)],[(1129.5,649),(1160,658.5),(1180,665),(1200,671.5),(1215,676),(1227,680),(1239,684)])):
    if n:P.append((f'W{k+1}n',(W,2.52,-Z[k]+.475),n,3))
    P.append((f'W{k+1}s',(W,2.52,-Z[k]-.475),s,3))
# upright line: name, x, z, y0, y1, two pixels, sigma
L=[('NW edge',W+.03,.03,.1,1.9,(742,880),(740,625),2),('pil edge',8.595,.03,.1,1.9,(659,870),(661,640),2),('col E',-1.16,-.45,.6,3.6,(264.5,740),(293.5,540),2),('col W',1.16,-.45,.6,3.6,(320.8,740),(350.3,540),2),
('NE edge',-W,.03,.2,1.9,(114,756),(127,684),3),('NE pil',-8.595,.03,.2,1.9,(124,752),(137,684),3),('anta W',3.40,.03,.3,3.5,(367,780),(388,575),3),('SW edge',W,-37.5,.5,1.9,(1277,755),(1262,707),3),
('W1 n',W,-13.425,2.6,4,(1120,645),(1104,570),3),('W2 n',W,-16.425,2.6,4,(1150,655),(1139,590),3)]
# level line on the west wall or front: name, two 3D ends, two pixels
E=[('joint W far',(W,J,-20),(W,J,-33),(1160,682),(1240,701),2),('lintel W',(W,HE,-18),(W,HE,-32),(1160,580),(1228,627),3),('teeth W',(W,-105.,-1),(W,-105.,-30),(1000,430),(1200,574),3),('teeth W near',(W,-105.,-1),(W,-105.,-6),(860,300),(1000,430),3),('teeth F',(-6,-105.,0),(8,-105.,0),(200,490),(640,268),3),('moulding F',(-6,-106.,0),(8,-106.,0),(200,503),(640,290),30),('joint F',(3.6,J,0),(8.5,J,0),(395,649),(660,626),2)]
Q=[-.45,8.595];S=[0,0,0];use_s='shift' in sys.argv
use_k='k1' in sys.argv
def cam(q):
    global Y;Y=[*q[7:11],q[13],q[13]-.3];Q[0],Q[1]=q[11],q[12];S[:]=q[15:18] if use_s else [0,0,0];R=Ro.from_rotvec(q[:3]).as_matrix();return R,q[3:6],q[6],(q[14] if use_k else 0)
def pr(X,c):
    R,e,f,k=c;X=np.array(X,float);X[1]=Y[int(-X[1])-101] if X[1]<-100 else X[1];X[2]=Q[0] if X[2]==-.45 else X[2];X[0]=Q[1] if X[0]==8.595 else X[0];v=R@(X-e);a,b=-v[0]/v[2],v[1]/v[2];a,b=a+S[0],b*(1+S[2])+S[1]
    r=(a*a+b*b)*k;return np.array([640+f*a*(1+r),H/2+f*b*(1+r)])
def off(q,a,b):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);w=q-a;return w[0]*d[1]-w[1]*d[0]
def res(q,full=False):
    c=cam(q);o=[]
    for n,X,u,s in P:o+=[(n+a,(pr(X,c)-u)[i],s) for i,a in enumerate((' u',' v'))]
    for n,x,z,y0,y1,a,b,s in L:o+=[(n+t,off(pr((x,y,z),c),a,b),s) for t,y in ((' lo',y0),(' hi',y1))]
    for n,A,B,a,b,s in E:o+=[(n+t,off(pr(X,c),a,b),s) for t,X in ((' 1',A),(' 2',B))]
    return o if full else [r/s for _,r,s in o]
R0=M[:3,:3];q0=[*Ro.from_matrix(R0).as_rotvec(),*(-R0.T@M[:3,3]),p['focal'],1.92,4.3,4.8,4.62,-.45,8.595,6.0]+[0]+([0,0,0] if use_s else [])
s=least_squares(res,q0,loss='soft_l1',x_scale=[.01,.01,.01,.1,.1,.1,10,.1,.1,.1,.1,.1,.1,.1,.01]+([.01,.01,.01] if use_s else []))
def show(q,t):
    o=res(q,True);a=np.abs([r for _,r,_ in o]);print(t,'median %.1f mean %.1f max %.1f'%(np.median(a),a.mean(),a.max()));return o
show(q0,'before');o=show(s.x,'after');print('eye',s.x[3:6].round(3),'f',s.x[6:].round(3),'(f, first joint, corner lintel, porch head, window heads, column z, pilaster edge)');print('; '.join(f'{n} {r:.1f}' for n,r,_ in o))
if 'write' in sys.argv:
    import shutil,os
    b=F.replace('.json','.before.json')
    if not os.path.exists(b):shutil.copy(F,b)
    # eye raised .05: column feet and published heights agree best
    R,e,f,_=cam(s.x);e=e+np.array([0,.05,0]);V=np.eye(4);V[:3,:3]=R;V[:3,3]=-R@e
    p.update(view=[float(x) for x in V.T.reshape(-1)],focal=round(float(f),3),camera=[round(float(x),5) for x in e],errors=[round(abs(float(r)),1) for _,r,_ in o],points=len(P)+len(L)+len(E))
    json.dump(p,open(F,'w'),ensure_ascii=False,indent=1);print('written')
