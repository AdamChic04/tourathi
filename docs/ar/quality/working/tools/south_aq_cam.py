import sys; sys.path.insert(0,'.')
from south_refine import *
from scipy.optimize import least_squares
id='aqaba-mamluk-castle'; p=json.load(open(SM+f'poses/{id}.json',encoding='utf8')); M0=np.array(p['view'],float).reshape(4,4).T; h=p['height']; f0=p['focal']
import math
U=[(-7.65,0,0,118.5,722.8),(-7.65,7,0,110.3,None),(-3.1,0,0,474,735),(-3.1,7.5,0,465.7,None),(2.525,0,0,918,735),(2.525,7,0,911.4,None),(-1.05,0,0,634,735),(-1.05,1.8,0,634.7,None),(1.05,0,0,800.4,735),(1.05,1.8,0,796.3,None)]
for w,a in ((1.8,0),): 
    U+=[(6.375,0,.6,1243.7,None),(6.375,5.7,.6,1232,None)]
def res(q,free):
    M=move(M0,q,None); f=f0*np.exp(q[6]); cy=h/2+q[7]*100*free[0]; cx=640+q[8]*100*free[1]; o=[]
    for i,(x,y,z,u,v) in enumerate(U):
        if x==-7.65: x+=q[9]
        if x==-3.1: x+=q[10]
        c=M@[x,y,z,1]; o.append(cx+f*c[0]/-c[2]-u)
        if v: o.append(cy-f*c[1]/-c[2]-v)
    return np.r_[o,q[6]*60,q[9]*20,q[10]*20,q[4]*0]
for free in ((0,0),(1,0),(1,1)):
    r=least_squares(res,np.zeros(11),args=(free,),x_scale=(.01,.01,.01,.1,.1,.1,.02,1,1,.1,.1)); M=move(M0,r.x,None); print(free,'cost',round(r.cost,1),'cam',np.round(-M[:3,:3].T@M[:3,3],2),'f',round(f0*np.exp(r.x[6]),1),'cy,cx',np.round(r.x[7:9]*100),'dx',np.round(r.x[9:],2)); print(np.round(r.fun,1))
if '--write' in sys.argv:
    r=least_squares(res,np.zeros(11),args=((0,0),),x_scale=(.01,.01,.01,.1,.1,.1,.02,1,1,.1,.1)); M=move(M0,r.x,None); f=f0*np.exp(r.x[6]); write(p,M,f)
