import pickle,sys,time,cv2,numpy as np
from er_render import *
P=pickle.load(open(HERE+'/cache/photos.pkl','rb')); out=[]
for a in sys.argv[2:]:
    id,k=a.split(':'); p=next(q for q in P if q['id']==id and q['key']==k); V,F,N=glb(id); t=time.time(); E=edges(V,F,N); t1=time.time(); h,w=p['im'].shape
    D,who=raster(V,F,p['V'],p['f'],p['cx'],p['cy'],w,h); t2=time.time(); X,T=visible(E,N,D,who,p['V'],p['f'],p['cx'],p['cy'],most=6000); t3=time.time(); print(a,len(F),len(E['X']),'edges %.1f raster %.1f vis %.1f s'%(t1-t,t2-t1,t3-t2),len(X))
    C=X@p['V'][:3,:3].T+p['V'][:3,3]; u=C[:,0]/-C[:,2]*p['f']+p['cx']; v=C[:,1]/C[:,2]*p['f']+p['cy']; im=cv2.cvtColor(p['im'],cv2.COLOR_GRAY2BGR)
    for x,y in zip(u,v): cv2.circle(im,(int(x),int(y)),1,(0,0,255),-1)
    im=cv2.copyMakeBorder(im,0,960-h if h<960 else 0,0,960-w,cv2.BORDER_CONSTANT); out.append(im[:720] if w>=h else cv2.resize(im,(720,720)))
H=max(i.shape[0] for i in out); W=max(i.shape[1] for i in out); out=[cv2.copyMakeBorder(i,0,H-i.shape[0],0,W-i.shape[1],cv2.BORDER_CONSTANT) for i in out]; out+= [out[0]*0]*(len(out)%2); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[i:i+2]) for i in range(0,len(out),2)]),[1,80])
