import numpy as np,cv2,pickle
from scipy.optimize import least_squares
SZ={193:(1920,1280),52:(1920,1292),53:(1920,1440),80:(1920,1441),7:(1136,624),900:(2488,1681),901:(2494,1688)}
F0={193:(853,.01),53:(1667,.06),80:(6380,.1),52:(1900,.6),7:(2400,.6),900:(3000,.6),901:(3500,.6)}
PP={193:2,53:4,80:40,52:15,7:250,900:250,901:250}
# plan priors: x east, z south; None = free
W=-12.81; B={'P1':(5.33,6.22),'P2':(-.46,.42),'P3':(-6.38,-5.47)}
P={}
def pt(n,x,z,sx=.06,sz=.06,y=None,sy=9): P[n]=(x,z,sx,sz,y,sy)
for p,(a,b) in B.items():
    for t,(x,z) in {'nw':(a,-.9),'sw':(a,0),'se':(b,0)}.items():
        s=(-.13 if 'w' in t else .13); zz=-.13 if t=='nw' else .13
        pt(p+t+'0',x,z,y=0,sy=.05); pt(p+t+'c',x+s,z+zz)
SAME=[[p+t+'c' for p in B for t in('nw','sw','se')]]
pt('ENDt',9.6,0,1,.05); pt('ENDn',9.6,-.9,1,.05); pt('GS',W,0); pt('GSl',W,0); pt('SEt',17.5,3.5); pt('NEt',17.5,-12.52); pt('TSWt',-17.5,3.5); pt('J',W,3.5,y=5,sy=3)
for w,x in(('W1',-7.5),('W2',-2),('W3',4)):
    for c in('tl','tr','bl','br'): pt(w+c,x,0,3,.1)
pt('NWc',W,-12.52,y=5,sy=3); pt('Mn',W,-12.52); pt('Ms',W,-1,sz=9); pt('TNr',-17.5,-7.72,y=5,sy=3); pt('TSl',-17.5,-.66); pt('TSr',-17.5,3.5)
for c in('wl','wr','wt'): pt(c,W,-4.4,.05,3)
OB={193:{'P3nwc':(791,655),'P3swc':(851,664),'P3sec':(924,658),'P2nwc':(1105,667),'P2swc':(1160,677),'P2sec':(1203,667),'P1nwc':(1267,667),'P1swc':(1297,674),'P1sec':(1331,668),'P2nw0':(1113,785),'P2sw0':(1158,800),'P2se0':(1188,783),'P1nw0':(1267,757),'P1sw0':(1303,765),'P1se0':(1323,752)},
52:{'P3swc':(512,905),'P3sec':(640,900),'P2swc':(1013,915),'P2sec':(1120,910),'P1swc':(1383,913),'P1sec':(1466,908),'ENDt':(1555,362),'W3tr':(1250,328),'W3br':(1240,432)},
80:{'P3swc':(477,756),'P3sec':(533,756),'P2swc':(686,771),'P2sec':(742,771),'P1swc':(896,774),'P1sec':(952,774),'ENDt':(1019,505),'W3tl':(809,505),'W3tr':(832,505),'GS':(237,472),'NEt':(1655,614),'W2tr':(605,505)},
901:{'W1tl':(740,574),'W1tr':(777,574),'W1bl':(740,633),'W1br':(777,633),'W2tl':(1028,565),'W2tr':(1058,565),'W3tl':(1328,566),'W3tr':(1376,566),'W3bl':(1328,632),'W3br':(1376,632),'ENDt':(1612,560),'GS':(527,520),'SEt':(2170,680),'TSWt':(268,620),'J':(455,None)},
53:{'W3tl':(870,397),'W3tr':(825,397),'W3bl':(870,468),'W3br':(825,468),'W2tl':(1200,385),'W2tr':(1172,385),'ENDn':(568,415)},
7:{'P3swc':(440,513),'P3sec':(463,513),'P1swc':(650,513),'P1sec':(669,513),'W3tl':(600,401),'W3tr':(615,401),'W2tr':(508,401),'ENDt':(698,402),'GS':(322,384),'SEt':(858,447),'NEt':(922,443),'TSWt':(261,428)},
900:{'NWc':(152,None),'TNr':(742,None),'GS':(1727,195),'GSl':(1727,330),'wl':(1125,462),'wr':(1257,462),'wt':(1190,270),'Mn':(150,812),'Ms':(1500,820),'TSl':(1755,350),'TSr':(2394,345)}}
# topmost sky point of each arch: photo -> arch -> (x,y), and which edge is seen
A={'A1':(-11.43,-6.38),'A2':(-5.47,-.46),'A3':(.42,5.33),'A4':(6.22,11.13)}
TOP={193:({'A1':(535,338),'A2':(1013,457),'A3':(1250,516)},-.9),52:({'A2':(790,612),'A3':(1215,655)},-.9),80:({'A2':(606,646),'A3':(813,653)},-.9),901:({'A2':(1060,739),'A3':(1355,747),'A4':(1642,741)},-.9),53:({'A4':(550,600),'A3':(863,597),'A2':(1190,577),'A1':(1530,553)},0),7:({'A2':(502,460),'A3':(604,462),'A4':(707,461),'A1':(402,457)},-.9)}
N=list(P); IX={n:i for i,n in enumerate(N)}; K=list(SZ)
def proj(c,X,k):
    Y=np.atleast_2d(X)@cv2.Rodrigues(c[:3])[0].T+c[3:6]; x,y=Y[:,0]/Y[:,2],Y[:,1]/Y[:,2]; q=1+c[9]*(x*x+y*y); f=np.exp(c[6]); return np.c_[f*x*q+SZ[k][0]/2+c[7],f*y*q+SZ[k][1]/2+c[8]]
def cam(C,T,k):
    C,T=np.array(C,float),np.array(T,float); z=T-C; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0.]); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.stack([x,y,z]); return np.r_[cv2.Rodrigues(R)[0].ravel(),-R@C,np.log(F0[k][0]),0,0,0]
I={193:cam((-13,1.7,6),(3,3,-1),193),52:cam((-9,1.6,14),(2,4,0),52),80:cam((85,1,115),(0,5,0),80),901:cam((0,2,60),(0,5,0),901),53:cam((-5,2,-28),(0,5,0),53),7:cam((20,2,110),(0,5,0),7),900:cam((-48,2,-4),(-12,5,-4),900)}
def arch(ab,z,h,b):
    t=np.linspace(0,np.pi,61); a,c=ab; return np.c_[(a+c)/2-(c-a)/2*np.cos(t),h-b+b*np.sin(t),np.full(61,z)]
def unpack(p): return p[:10*len(K)].reshape(-1,10),p[10*len(K):10*len(K)+3*len(N)].reshape(-1,3),p[-3:]
def res(p,full=False):
    C,X,g=unpack(p); R=[]; T=[]
    for i,k in enumerate(K):
        ns=[n for n in OB[k]]; q=proj(C[i],X[[IX[n] for n in ns]],k); s=max(SZ[k])/1600
        for n,u in zip(ns,q):
            o=OB[k][n]; e=[(u[0]-o[0])/s,0 if o[1] is None else (u[1]-o[1])/s]; R+=e; T.append((k,n,round(e[0],1),round(e[1],1)))
        if k in TOP:
            for a,o in TOP[k][0].items():
                q=proj(C[i],arch(A[a],TOP[k][1],g[0],g[1]),k); m=q[:,1].argmin(); e=[(q[m,0]-o[0])/s/5,(q[m,1]-o[1])/s]; R+=e; T.append((k,a,round(e[0]*5,1),round(e[1],1)))
    R=np.array(R)/2.5; R=R/np.maximum(np.abs(R),1e-9)*np.sqrt(2*(np.sqrt(1+R*R)-1)); Q=[]
    for i,k in enumerate(K): Q+=[(C[i,6]-np.log(F0[k][0]))/F0[k][1],C[i,7]/PP[k],C[i,8]/PP[k],C[i,9]/.03]
    for n,(x,z,sx,sz,y,sy) in P.items():
        v=X[IX[n]]; Q+=[(v[0]-x)/sx,(v[2]-z)/sz,(v[1]-(4 if y is None else y))/(50 if y is None else sy)]
    for gset in SAME: ys=X[[IX[n] for n in gset],1]; Q+=list((ys-g[2])/.03)
    for w in('W1','W2','W3'):
        t={c:X[IX[w+c]] for c in('tl','tr','bl','br')}; Q+=[(t['tl'][1]-t['tr'][1])/.05,(t['bl'][1]-t['br'][1])/.05,(t['tl'][0]-t['bl'][0])/.05,(t['tr'][0]-t['br'][0])/.05]
    Q+=[(X[IX['ENDt']][0]-X[IX['ENDn']][0])/.15,(X[IX['ENDt']][1]-X[IX['ENDn']][1])/.15,(g[0]-5)/3,(g[1]-2.4)/.4,(X[IX['wl']][1]-X[IX['wr']][1])/.05]
    if full: return T
    return np.r_[R,Q]
def start(): 
    X=[]
    for n,(x,z,_,_,y,_) in P.items():
        X.append((x,y if y is not None else 2.6 if n[-1]=='c' and n[0]=='P' else 8 if n in('ENDt','ENDn','GS','W1tl','W1tr','W2tl','W2tr','W3tl','W3tr') else 6,z))
    return np.r_[np.concatenate([I[k] for k in K]),np.ravel(X),5,2.4,2.6]
if __name__=='__main__':
    import time; t=time.time(); p=start()
    # each camera first, with the points fixed
    for i,k in enumerate(K):
        s=slice(10*i,10*i+10)
        def f(c): q=p.copy(); q[s]=c; return res(q)
        p[s]=least_squares(f,p[s],x_scale=np.r_[np.full(3,.1),np.full(3,3),.2,20,20,.02],max_nfev=60).x
    r=least_squares(res,p,x_scale=np.r_[np.tile(np.r_[np.full(3,.05),np.full(3,1),.1,20,20,.02],len(K)),np.full(len(N)*3+3,.2)],max_nfev=120); C,X,g=unpack(r.x)
    print('cost',r.cost,round(time.time()-t),'s crown',g.round(2))
    for i,k in enumerate(K): c=C[i]; print(k,'pos',(-cv2.Rodrigues(c[:3])[0].T@c[3:6]).round(1),'f',round(np.exp(c[6])),'pp',c[7:9].round(),'k',c[9].round(3))
    for n in N:
        if n[0]!='P' : print(n,X[IX[n]].round(2),end=' | ')
    print(); T=res(r.x,True)
    for k in K: print(k,[(n,a,b) for q,n,a,b in T if q==k])
    pickle.dump(r.x,open('cams.pkl','wb'))
