"""fit_view.py out_folder [ids]: photo with the edges of the standing parts in red, at full size, cropped to them"""
import sys,os; sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import numpy as np,cv2,simulation_match as S,photo_edges as pe
from concurrent.futures import ProcessPoolExecutor
PO='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/poses'
def one(a):
    i,out=a; h=round(i['height']); im=cv2.resize(cv2.imread(i['photo']),(1280,h),interpolation=cv2.INTER_AREA); V,F,N=pe.glb(i['id']); M=np.array(i['view'],float).reshape(4,4).T; f=i['focal']
    D,w=pe.raster(V,F,M,f/2,320,h/4,640,h//2); X,T=pe.visible(pe.edges(V,F,N,step=.04,most=200000),N,D,w,M,f,640,h/2,k=2.,most=60000)
    P=pe.Pose(M,X.mean(0),f,640,h/2); u,v,_,_=[z[0] for z in P.lines(np.zeros((1,4)),X,T)]; a=im.copy(); s=2; a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for x,y in zip((u*s).astype(int),(v*s).astype(int)): 
        if 0<=x<a.shape[1]-1 and 0<=y<a.shape[0]-1: a[y:y+2,x:x+2]=(0,0,255)
    x0,x1=np.clip([np.quantile(u,.01)-40,np.quantile(u,.99)+40],0,1280); y0,y1=np.clip([np.quantile(v,.01)-40,np.quantile(v,.99)+40],0,h); a=a[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]
    k=min(1,1500/a.shape[1],1000/a.shape[0]); cv2.imwrite(f"{out}/{i['id']}.jpg",cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),[1,85]); return i['id']
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); L=[i for i in S.sites(PO).values() if len(sys.argv)<3 or i['id'] in sys.argv[2:]]
    with ProcessPoolExecutor(4) as p: print(len(list(p.map(one,[(i,out) for i in L]))))
