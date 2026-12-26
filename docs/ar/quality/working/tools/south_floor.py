"""south_floor.py id  x,y[,height] ...: pixels of the photo at 1280 wide -> world point on the plane y=height"""
import sys,json,numpy as np
from south_refine import SM
def ground(p,u,v,y=0.):
    M=np.array(p['view'],float).reshape(4,4).T; R=M[:3,:3]; c=-R.T@M[:3,3]; d=R.T@np.array([(u-640)/p['focal'],-(v-p['height']/2)/p['focal'],-1.]); t=(y-c[1])/d[1]; return c+d*t
if __name__=='__main__':
    p=json.load(open(SM+f'poses/{sys.argv[1]}.json',encoding='utf8'))
    for a in sys.argv[2:]: q=[float(k) for k in a.split(',')]; print(a,np.round(ground(p,*q),2))
