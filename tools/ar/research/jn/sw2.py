from unroll import *
def ncc(a,b):
    a=a-cv2.blur(a,(31,31)); b=b-cv2.blur(b,(31,31)); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
IM={}
def grab(k,x0,x1,y0,y1,z,n=350):
    X,Y=np.meshgrid(np.linspace(x0,x1,int(n*(x1-x0))),np.linspace(y1,y0,int(n*(y1-y0)))); return cv2.cvtColor(sample(k,np.dstack([X,Y,np.full(X.shape,z)])),cv2.COLOR_BGR2GRAY).astype(np.float32)
for name,cx,y0,y1,hw,zs in(('porch L2 shaft',-1.10,-.6,.6,.06,np.arange(1.6,2.5,.02)),('porch R1 shaft',1.08,-.6,.6,.06,np.arange(1.6,2.5,.02)),('porch L1',-1.9,-.6,.5,.06,np.arange(1.6,2.5,.02)),('porch R2',1.88,-.6,.6,.06,np.arange(1.6,2.5,.02)),('small L',-1.1,-1.1,-.7,.06,np.arange(.6,1.3,.015)),('small R',1.06,-1.15,-.95,.06,np.arange(.6,1.3,.015)),('basin wall',0,-1.12,-.95,.9,np.arange(.45,.75,.01)),('bowl side',.03,-1.2,-1.12,.12,np.arange(.8,1.3,.015))):
    for a,b in((23,68),(51,3),(30,75),(50,54)):
        if min(m.cam(a)[2],m.cam(b)[2])<zs[-1]: continue
        best=(-1,0,0)
        for dx in(-.06,-.03,0,.03,.06) if hw<.1 else (0,):
            v=[]
            for z in zs:
                p,q=(grab(k,cx+dx-hw,cx+dx+hw,y0,y1,z) for k in(a,b)); v.append(ncc(p,q) if min((p>0).mean(),(q>0).mean())>.9 else -1)
            i=int(np.argmax(v))
            if v[i]>best[0]: best=(v[i],zs[i],cx+dx)
        if best[0]>.25: print('SW',name,(a,b),'front z',round(best[1],3),'ncc',round(best[0],2),'x',round(best[2],2),flush=True)
