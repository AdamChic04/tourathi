import cv2,numpy as np,pickle
from scipy.optimize import least_squares
from cm import CM
d=pickle.load(open('ba7.pkl','rb')); C=d['C']; TR=d['TR']; Y=d['Y']; W,H=d['SZ'][146]; S=max(W,H)
R=lambda r:cv2.Rodrigues(np.array(r[:3],float))[0]; cen=lambda r:-R(r).T@np.array(r[3:6]); c145=cen(C[145])
ids=[i for i in Y if 146 in TR[i] and len(TR[i])>=3]; X=np.array([Y[i] for i in ids]); U=np.array([TR[i][146] for i in ids],float); print(len(ids),'145 at',c145.round(1),'146 at',cen(C[146]).round(1))
def proj(p,c):
    Q=(X-c)@cv2.Rodrigues(p[:3])[0].T; u=Q[:,:2]/Q[:,2:]; r2=(u**2).sum(1); return u*(1+p[4]*r2)[:,None]*p[3]*S+[W/2,H/2+p[5]*S]
for name,c in (('as solved',cen(C[146])),('standing with 145',c145),('1 m nearer',c145+[0,0,-1]),('1 m farther',c145+[0,0,1]),('free',None)):
    r=C[146]; p0=np.r_[r[:3],r[6]*(47/37 if c is not None and c[2]>42 else 1),0.,0.]
    if c is None: p0=np.r_[p0,c145]; f=lambda p:np.r_[((proj(p,p[6:9])-U)/(S/1600)).ravel(),p[5]/.004,p[4]/.05]
    else: f=lambda p:np.r_[((proj(p,c)-U)/(S/1600)).ravel(),p[5]/.004,p[4]/.05]
    s=least_squares(f,p0,loss='soft_l1',x_scale=np.r_[.001,.001,.001,.01,.05,.005,[.5]*(len(p0)-6)]); q=s.x; e=np.linalg.norm(proj(q,q[6:9] if c is None else c)-U,axis=1)/(S/1600)
    print(name,'f',q[3].round(3),'k',q[4].round(3),'cy',q[5].round(4),'px median',np.median(e).round(2),'90%',np.percentile(e,90).round(2),'in 3px',(e<3).sum(),q[6:].round(1))
f=lambda p:np.r_[((proj(p,c145)-U)/(S/1600)).ravel(),p[5]/.004,p[4]/.05]
p=least_squares(f,np.r_[C[146][:3],C[146][6]*1.27,0,0],loss='soft_l1',x_scale=[.001,.001,.001,.01,.05,.005]).x
new=np.array(C[146],float); new[:3]=p[:3]; new[3:6]=-R(p)@c145; new[6]=p[3]; new[7]=p[4]; new[8]=p[5]; print(new); C[146]=new; pickle.dump(d,open('ba7b.pkl','wb'))
