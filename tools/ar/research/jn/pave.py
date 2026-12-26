from scale import *
G=np.load('cloud.npz')['G']; x,y,z=G.T
# paving: pick the same slab corners by hand is unnecessary; fit a plane to low points between basin steps and porch
k=(z>.8)&(z<1.95)&(np.abs(x)<1.0)&(y<-1.2)&(y>-1.42); print('low points',k.sum())
A=np.c_[x[k],z[k],np.ones(k.sum())]; w=np.ones(k.sum(),bool)
for _ in range(6): c=np.linalg.lstsq(A[w],y[k][w],rcond=None)[0]; e=y[k]-A@c; w=np.abs(e)<.02
print('plane',c.round(4),'n',w.sum(),'sd',e[w].std().round(4)); lev=lambda X,Z:c[0]*X+c[1]*Z+c[2]
for q in((0,.8),(0,1.4),(0,1.9)): print(q,round(lev(*q),3))
o=[]
for p,(h,f,k_,H) in {'man A':((747,1019),(725,1364),13,1.76),'man B':((809,1014),(820,1366),13,1.76),'cap lean':((897,1134),(888,1305),51,1.74),'woman hat':((981,1135),(985,1307),51,1.68),'hat man':((548,897),(553,1128),3,1.84),'cap man':((389,839),(396,969),5,1.78),'woman':((636,845),(640,980),5,1.64),'woman hat2':((716,829),(722,978),5,1.71)}.items():
    a,d=ray(k_,f); t=1
    for _ in range(30): P=a+d*t; t+=(lev(P[0],P[2])-P[1])/(d[1]-c[1]*d[2]-c[0]*d[0])
    P=a+d*t; a,e=ray(k_,h); s=((P[0]-a[0])*e[0]+(P[2]-a[2])*e[2])/(e[0]**2+e[2]**2); hh=(a+e*s)[1]-P[1]; o.append(H/hh); print(p,P.round(2),'h',hh.round(4),'R',round(H/hh,2))
o=np.array(o); print('mean',o.mean().round(2),'median',np.median(o).round(2),'sd',o.std(ddof=1).round(2))
