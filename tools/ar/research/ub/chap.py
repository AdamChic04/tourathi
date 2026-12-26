from cm import CM; import numpy as np
M=CM(); Y=np.array(list(M.Y.values()))
for n,x0 in(('S wall',-13),('N wall',-.3)):
    w=(abs(Y[:,0]-x0)<1.2)&(Y[:,2]>1)&(Y[:,2]<18.5)&(Y[:,1]>2.5)&(Y[:,1]<6.7); P=Y[w]
    for _ in range(4): a,b=np.polyfit(P[:,2],P[:,0],1); r=P[:,0]-a*P[:,2]-b; P=P[abs(r)<max(.12,2*np.median(abs(r)))]
    print(n,len(P),'x at z=0',b.round(2),'at 19',(b+19*a).round(2),'spread',np.std(P[:,0]-a*P[:,2]-b).round(3),np.percentile(P[:,2],[5,95]).round(1))
w=(abs(Y[:,2]-19)<1)&(Y[:,0]>-13)&(Y[:,0]<-.5)&(Y[:,1]>2.3); a,b=np.polyfit(Y[w][:,0],Y[w][:,2],1); print('E wall z at x=-13,-.3',(b-13*a).round(2),(b-.3*a).round(2),w.sum())
