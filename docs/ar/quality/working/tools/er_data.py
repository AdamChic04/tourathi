"""One list of solved photos for the edge experiment: undistorted grey picture 960 px on the long side, pinhole camera, view matrix (OpenGL axes, model frame).
python -X utf8 er_data.py   -> cache/photos.pkl"""
import json,glob,os,pickle,struct,sys
import numpy as np,cv2
S=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); C=os.path.join(S,'qa/tools/cache'); os.makedirs(C,exist_ok=True)
SIDE=960
def colmap(d):
    b=open(d+'/cameras.bin','rb').read(); n,=struct.unpack_from('<Q',b,0); o=8; cam={}
    for _ in range(n):
        i,m,w,h=struct.unpack_from('<IiQQ',b,o); o+=24; k={0:3,1:4,2:4,3:5,4:8}[m]; cam[i]=(m,w,h,struct.unpack_from(f'<{k}d',b,o)); o+=8*k
    b=open(d+'/images.bin','rb').read(); n,=struct.unpack_from('<Q',b,0); o=8; out={}
    for _ in range(n):
        i,*q=struct.unpack_from('<I7d',b,o); o+=60; c,=struct.unpack_from('<I',b,o); o+=4; e=b.index(b'\0',o); name=b[o:e].decode(); o=e+1; p,=struct.unpack_from('<Q',b,o); o+=8+24*p; out[name]=(q,cam[c])
    return out
def quat(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def pack(id,key,img,f,cx,cy,r,R,c,w,h):
    im=cv2.imread(img,0)
    if im is None: print('no',img); return None
    s0=im.shape[1]/w; K=np.array([[f*s0,0,cx*s0],[0,f*s0,cy*s0],[0,0,1.]])
    if r: im=cv2.undistort(im,K,np.array([r,0,0,0.]))
    s=SIDE/max(im.shape); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    V=np.eye(4); V[:3,:3]=np.diag([1,-1,-1])@R; V[:3,3]=-V[:3,:3]@c
    return dict(id=id,key=str(key),im=im,f=f*s0*s,cx=cx*s0*s,cy=cy*s0*s,V=V)
if __name__=='__main__':
    P=[]
    for g in sorted(glob.glob(S+'/sm/poses/*.json')):
        if 'texts' in g: continue
        j=json.load(open(g,encoding='utf8')); V=np.array(j['view']).reshape(4,4).T; R=np.diag([1,-1,-1])@V[:3,:3]; c=-V[:3,:3].T@V[:3,3]
        P.append(pack(j['id'],'sim',S+'/sm/'+j['photo'],j['focal'],640,j['height']/2,0,R,c,1280,j['height']))
    A=np.load(S+'/jn/frame.npz')
    for name,(q,(m,w,h,p)) in colmap(S+'/jn/sp/0').items():
        R=quat(q[:4]); cen=-R.T@np.array(q[4:]); f,cx,cy=p[0],p[1],p[2]; r=p[3] if m==2 else 0
        c=(((cen-A['o'])@A['A'].T)*float(A['k'])+[0,.87,0])*5.5; P.append(pack('jerash-nymphaeum',name[:3],S+'/jn/ph/'+name,f,cx,cy,r,R@A['A'].T,c,w,h))
    for d,id in(('ah','amman-temple-of-hercules'),('qb','petra-qasr-al-bint')):
        for k,c in pickle.load(open(f'{S}/{d}/allcams.pkl','rb')).items():
            img=next((x for x in(f'{S}/{d}/ph1/{k:03d}.jpg',f'{S}/{d}/ph/{k:03d}.jpg') if os.path.exists(x)),'?'); P.append(pack(id,f'{k:03d}',img,c['f'],c['cx'],c['cy'],c['r'],c['R'],c['c'],c['w'],c['h']))
    d=pickle.load(open(S+'/ub/ba9.pkl','rb'))
    for k,r in d['C'].items():
        W,H=d['SZ'][k]; f=r[6]*max(W,H); R=cv2.Rodrigues(np.array(r[:3]))[0]; c=-R.T@r[3:6]-[0,1.33,0]; P.append(pack('mafraq-umm-al-jimal-barracks',f'{k:03d}',f'{S}/ub/ph2/{k:03d}.jpg',f,W/2,H/2+r[8]*max(W,H),r[7],R,c,W,H))
    P=[p for p in P if p]; pickle.dump(P,open(C+'/photos.pkl','wb'))
    import collections; print(len(P),collections.Counter(p['id'] for p in P))
    for p in P:
        if p['key']!='sim': v=p['V']; print(p['id'][:12],p['key'],(-v[:3,:3].T@v[:3,3]).round(1),round(p['f']),end=' | ')
