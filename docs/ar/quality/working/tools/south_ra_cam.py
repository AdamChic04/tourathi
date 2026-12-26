"""Second camera for the south wall of St Stephen: photo D 2813 (1920 x 1278). Church frame x east, y up, z south."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
PT=[((11.5,0,2.8),(543,625)),((6.58,.1,2.91),(915,893)),((6.58,.1,3.57),(980,838)),((5.92,.1,3.57),(1050,890)),((5.92,.1,2.91),(990,960)),
    ((11.67,0,2.91),(538,616)),((11.67,0,3.57),(598,591)),((12.1,.1,2.2),(452,622)),((17.15,.36,2.6),(301,439)),((17.15,.36,3.6),(381,428)),((17.15,.36,5.85),(519,397)),((17.15,2.7,4.4),(388,233))]
X=np.array([p[0] for p in PT],float); U=np.array([p[1] for p in PT],float)
def proj(q,P):
    c=(np.asarray(P,float)-q[:3])@R.from_rotvec(q[3:6]).as_matrix().T
    return np.c_[960+q[6]*c[:,0]/c[:,2],639+q[6]*c[:,1]/c[:,2]]
def look(e,t):
    z=np.subtract(t,e); z=z/np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); return R.from_matrix(np.array([x,np.cross(z,x),z])).as_rotvec()
def solve(skip=None):
    k=[i for i in range(len(X)) if i!=skip]; best=None
    for e in ((3,4.5,.5),(4,4.5,-1),(5,4.5,0),(2,4.5,-1)):
        r=least_squares(lambda q:(proj(q,X[k])-U[k]).ravel(),[*e,*look(e,(12,0,5)),760],loss='soft_l1',f_scale=5)
        if best is None or r.cost<best.cost: best=r
    return best.x
Q=solve()
if __name__=='__main__':
    print(Q.round(2)); print((proj(Q,X)-U).round(1).tolist())
    for i in range(len(X)): print(i,solve(i)[[0,1,2,6]].round(2))
