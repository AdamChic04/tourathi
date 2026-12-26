import sys; sys.path.insert(0,'.')
from south_refine import *
from scipy.optimize import least_squares
id='madaba-mount-nebo-basilica'; p=json.load(open(SM+f'poses/{id}.json',encoding='utf8')); M0=np.array(p['view'],float).reshape(4,4).T; h=p['height']
N=(2.3,4.9,7.6,10.2,12.8,15.5,18.1,20.9); S=(2.3,4.9,7.5,10.2,12.8,15.4,18.2,20.8)
NT=(4.67,2.22,2.10,2.46,1.79,2.55,1.77,2.18); ST=(1.81,2.14,2.28,2.09,2.31,2.23,1.83,2.25)
def pr(M,f,X): c=M@[*X,1]; return 640+f*c[0]/-c[2],h/2-f*c[1]/-c[2],-c[2]
for i in range(8): print(i,[round(v,1) for v in pr(M0,p['focal'],(-3.38,NT[i]+.05,2.3-N[i]))],[round(v,1) for v in pr(M0,p['focal'],(3.38,ST[i]+.05,2.3-S[i]))])
# axis u, top v, measured in the picture at 1280 wide
L=[(73,272),(224.5,264),(310,355),(368,299),(415,366),(454,340)]; R=[(1195,259.5),(1038.5,308),(947,299.5),(894.5,319.5),(853,357),(827,339)]
for a in (1,2):
  for b in (1,2):
    if a+6>8 or b+6>8: continue
    def res(q,full=False):
        M=move(M0,q,None); f=p['focal']*np.exp(q[6]); o=[]
        for k,(u,v) in enumerate(L): x=pr(M,f,(-3.38,(NT[a+k]+.05),2.3-N[a+k]+.27)); w=.6 if k>3 else 1; o+=[(pr(M,f,(-3.38 if (u,v) in L else 3.38,1.6,2.3-(N[a+k] if (u,v) in L else S[b+k])))[0]-u)*w*(k<5),(x[1]-v)*w]
        for k,(u,v) in enumerate(R): x=pr(M,f,(3.38,(ST[b+k]+.05),2.3-S[b+k]+.27)); w=.6 if k>2 else 1; o+=[(pr(M,f,(-3.38 if (u,v) in L else 3.38,1.6,2.3-(N[a+k] if (u,v) in L else S[b+k])))[0]-u)*w*(k<5),(x[1]-v)*w]
        for X,v in (((-3.38,0,2.3-N[a]+.42),668),((-3.38,0,2.3-N[a+1]+.42),585),((3.38,0,2.3-S[b]+.42),665)): o.append((pr(M,f,X)[1]-v)*.4)
        return np.array(o)
    r=least_squares(res,np.zeros(7),loss='soft_l1',f_scale=2,x_scale=(.01,.01,.01,.1,.1,.1,.02)); M=move(M0,r.x,None); f=p['focal']*np.exp(r.x[6]); print(a,b,round(r.cost,1),'cam',np.round(-M[:3,:3].T@M[:3,3],2),'f',round(f,1)); print(np.round(r.fun,1))
    if '--write' in sys.argv and (a,b)==(2,2): write(p,M,f); draw(id,p,M,f,SM+f'../qa/match/fit_new/{id}_r.jpg')
