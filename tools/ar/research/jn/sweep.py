from unroll import *
def tex(k,x0,x1,z0,z1,lev,n=220):
    X,Z=np.meshgrid(np.linspace(x0,x1,int(n*(x1-x0)/.5)),np.linspace(z0,z1,int(n*(z1-z0)/.5))); im=sample(k,np.dstack([X,np.full(X.shape,lev),Z])); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); return g
def ncc(a,b):
    a=a-cv2.blur(a,(41,41)); b=b-cv2.blur(b,(41,41)); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
R={}
for (x0,x1,z0,z1) in((-.9,-.4,1.2,1.7),(.35,.85,1.2,1.7),(-.4,.1,1.4,1.9),(.1,.6,1.4,1.9)):
    for a,b in((30,51),(51,0),(30,0),(51,23),(51,3),(75,51),(29,51),(30,62)):
        if min(m.cam(a)[2],m.cam(b)[2])<z1+.1 : continue
        L=np.arange(-1.34,-1.18,.004); v=[]
        for l in L:
            p,q=tex(a,x0,x1,z0,z1,l),tex(b,x0,x1,z0,z1,l); v.append(ncc(p,q) if (p>0).mean()>.9 and (q>0).mean()>.9 else -1)
        i=int(np.argmax(v)); 
        if v[i]>.12: print((x0,z0),(a,b),'level',L[i].round(3),'ncc',round(v[i],2),'next',round(np.median(v),2),flush=True)
