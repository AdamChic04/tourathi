import cams as M,numpy as np,cv2,pickle,time,sys
from scipy.optimize import least_squares
from scipy.sparse import csr_matrix
K=M.K; H={193:(1.7,.5),52:(1.7,1),53:(1.5,1),80:(2,1.5),7:(2,1.5),900:(2.5,1.2),901:(2.5,1.2)}
M.OB[7].pop('TSWt',None); M.P['TSWt']=(-17.5,3.5,.5,.06,None,9)
def cen(c): return -cv2.Rodrigues(c[:3])[0].T@c[3:6]
def F(p): C=M.unpack(p)[0]; return np.r_[M.res(p),[(cen(C[i])[1]-H[k][0])/H[k][1]*2 for i,k in enumerate(K)]]
def jac(p,G,S):
    f0=F(p); J=np.zeros((len(f0),len(p))); 
    for g in G:
        d=np.zeros(len(p)); d[g]=1e-5; f=(F(p+d)-f0)/1e-5
        for j in g: r=S[:,j]; J[r,j]=f[r]
    return J
if __name__=='__main__':
    t=time.time(); p=pickle.load(open('cams.pkl','rb')); n=len(p); f0=F(p); S=np.zeros((len(f0),n),bool); rng=np.random.default_rng(0)
    for q in (p,p+rng.normal(0,1e-3,n)):
        b=F(q)
        for j in range(n): d=q.copy(); d[j]+=1e-4; S[:,j]|=F(d)!=b
    G=[]
    for j in np.argsort(-S.sum(0)):
        for g in G:
            if not (g[1]&S[:,j]).any(): g[0].append(j); g[1]|=S[:,j]; break
        else: G.append([[j],S[:,j].copy()])
    G=[g[0] for g in G]; print('groups',len(G),round(time.time()-t,1))
    xs=np.r_[np.tile(np.r_[np.full(3,.05),np.full(3,1),.1,20,20,.02],len(K)),np.full(len(M.N)*3+3,.2)]; best=None
    for s in range(3):
        q=p.copy()
        if s: 
            for i,k in enumerate(K): c=M.unpack(q)[0][i]; o=cen(c); o[1]=H[k][0]; q[10*i:10*i+10]=np.r_[M.cam(o*(1 if s==1 else [.9,1,.8]),(0,4.5,-1) if k not in(900,193) else (-12,5,-4) if k==900 else (3,3,-1),k)]
        r=least_squares(F,q,jac=lambda x:jac(x,G,S),x_scale=xs,max_nfev=150); print(s,round(r.cost,1),round(time.time()-t,1),flush=True)
        if best is None or r.cost<best.cost: best=r
        if time.time()-t>60: break
    p=best.x; C,X,g=M.unpack(p); print('crown h, rise, cap h',g.round(2))
    for i,k in enumerate(K): print(k,'pos',cen(C[i]).round(1),'f',round(np.exp(C[i,6])),'pp',C[i,7:9].round(),'k',C[i,9].round(3))
    for n in M.N:
        if n[0]!='P': print(n,X[M.IX[n]].round(2),end=' | ')
    print(); T=M.res(p,True)
    for k in K: print(k,' '.join(f'{n}:{float(a)},{float(b)}' for q,n,a,b in T if q==k))
    pickle.dump(p,open('cams2.pkl','wb'))
