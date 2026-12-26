import sys; sys.path.insert(0,'.')
from south_refine import *
from scipy.optimize import least_squares
id='tafilah-khirbet-edh-dharih-temple'; p=json.load(open(SM+f'poses/{id}.before.json',encoding='utf8')); M0=np.array(p['view'],float).reshape(4,4).T; h=p['height']
def pr(M,f,X): c=M@[*X,1]; return 640+f*c[0]/-c[2],h/2-f*c[1]/-c[2]
# picture: (x,y,z of the model, u, v or None, weight)
F=[((-2.55,2,0),349,None,1),((2.35,2,0),606,None,1),((-2.55,0,.65),None,928,1),((2.35,0,.65),None,973,1)]
B=[((-2.7,3.5,-13.5),780,None,.3),((-2.8,3.5,-15.3),831,None,.3),((-2.8,3.5,-16.9),865,None,.3),((-2.6,3.2,-18.7),905,None,.3),((3.2,3.3,-13.55),1042,None,.3),((3.35,3.3,-15.2),1085,None,.3),((3.4,4,-18.7),1145,None,.3)]
B+=[((-2.8,2.5,-15.3+.4),831,679,.5),((-2.8,2.5,-16.9+.4),865,679,.5),((3.35,2.5,-15.2+.4),1085,694,.5)]
fixed_ends='--ends' in sys.argv
def res(q):
    M=move(M0,q,None); f=p['focal']*np.exp(q[6]); o=[]
    for X,u,v,w in F+B:
        a,b=pr(M,f,X)
        if u: o.append((a-u)*w)
        if v: o.append((b-v)*w)
    xw,xe=(-8.5,8.5) if fixed_ends else q[7:9]
    a,b=pr(M,f,(xw,0,.62)); o+=[a-80,b-886]; a,b=pr(M,f,(xe,0,.62)); o+=[a-992,b-1026]; o.append(q[6]*100)
    return np.array(o)
q0=np.r_[np.zeros(7),-8.4,8.4]
r=least_squares(res,q0,x_scale=(.01,.01,.01,.1,.1,.1,.02,.1,.1)); M=move(M0,r.x,None); f=p['focal']*np.exp(r.x[6]); print('cost',round(r.cost,1),'cam',np.round(-M[:3,:3].T@M[:3,3],2),'f',round(f,1),'ends',np.round(r.x[7:],2)); print(np.round(r.fun,1))
for n,X in dict(ledgeNW=(-2.7,2.5,-13.5),top1=(-2.55,3.8,.0),top2=(2.35,2.5,0),bw=(-4.85,0,.4),be=(4.8,0,.4),ne=(8.4,0,-21.1)).items(): print(n,np.round(pr(M,f,X),1),'was',np.round(pr(M0,p['focal'],X),1))
if '--write' in sys.argv: write(json.load(open(SM+f'poses/{id}.json',encoding='utf8')),M,f); draw(id,p,M,f,SM+f'../qa/match/fit_new/{id}_r.jpg',(60,580,1280,1100))
