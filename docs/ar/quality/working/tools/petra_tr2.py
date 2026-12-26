import json,sys,numpy as np,cv2
from petra_tr1 import *
out=Q/'../dl/fix_petra/tr'; pose=json.load(open(Q/'../../sm/poses/petra-treasury.json',encoding='utf8'))
ph=cv2.imdecode(np.fromfile(str(Q/'../dl/fix_petra/kz2025.jpg'),np.uint8),1); ph=cv2.resize(ph,(2560,1920),interpolation=cv2.INTER_AREA)
V=np.array(pose['view']).reshape(4,4); V=V.T if abs(V[3,3]-1)>1e-6 or abs(V[3,:3]).sum()>1e-6 else V
f=pose['focal']*2
def proj(p):
    c=p@V[:3,:3].T+V[:3,3]; return np.c_[1280+f*c[:,0]/-c[:,2],960-f*c[:,1]/-c[:,2]]
yy,xx=np.mgrid[0:H,0:W].astype(float); box=np.s_[130:960,340:1000]
tex=cv2.imread(str(Q/'treasury_texture.orig.png'))[box]
mp=proj(world(xx[box],yy[box])).reshape(830,660,2).astype(np.float32)
def smooth(im): 
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); return cv2.createCLAHE(3,(8,8)).apply(g)
tot=np.zeros_like(mp)
for it in range(4):
    im=cv2.remap(ph,mp[...,0],mp[...,1],cv2.INTER_LINEAR)
    fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl.setUseSpatialPropagation(True); fl.setFinestScale(1); fl.setVariationalRefinementAlpha(40)
    fw=fl.calc(smooth(tex),smooth(im),None); fw=cv2.GaussianBlur(fw,(0,0),[9,6,4,3][it]); print(it,np.median(np.linalg.norm(fw,axis=2)),np.percentile(np.linalg.norm(fw,axis=2),95))
    gx,gy=np.meshgrid(np.arange(660,dtype=np.float32),np.arange(830,dtype=np.float32))
    mp=cv2.remap(mp,gx+fw[...,0],gy+fw[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if it==0: cv2.imwrite(str(out/'w0.png'),im)
im=cv2.remap(ph,mp[...,0],mp[...,1],cv2.INTER_LINEAR); np.save(out/'map.npy',mp); cv2.imwrite(str(out/'warp.png'),im); cv2.imwrite(str(out/'tex.png'),tex)
c=np.kron((np.indices((9,7)).sum(0)%2),np.ones((96,96)))[:830,:660,None]
cv2.imwrite(str(out/'side.jpg'),np.hstack([cv2.imread(str(out/'w0.png')),im,np.where(c>0,tex,im).astype(np.uint8)]))
