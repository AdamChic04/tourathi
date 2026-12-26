"""irbid_colour.py <pictures folder> <ids>: per colour of the model (vertex colour) the median of the photo and of the drawn model at the same pixels."""
import sys,struct,json; sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import numpy as np,cv2,simulation_match as S,photo_edges as pe
PO='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/poses'
def cols(id):
    b=open(pe.ROOT/f'assets/ar/{id}/model.glb','rb').read(); n,=struct.unpack('<I',b[12:16]); d=json.loads(b[20:20+n]); p=d['meshes'][0]['primitives'][0]; a=d['accessors'][p['attributes']['COLOR_0']]; v=d['bufferViews'][a['bufferView']]
    t=np.dtype({5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]); return np.ndarray((a['count'],4),t,b,28+n+v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride') or 4*t.itemsize,t.itemsize)).copy()
for i in [i for i in S.sites(PO).values() if i['id'] in sys.argv[2:]]:
    h=round(i['height']); im=cv2.imread(f"{sys.argv[1]}/{i['id']}.jpg"); ph,mo=im[:,:1280],im[:,1280:]
    V,F,N=pe.glb(i['id']); M=np.array(i['view'],float).reshape(4,4).T; D,w=pe.raster(V,F,M,i['focal'],640,h/2,1280,h); C=cols(i['id'])[F[:,0],:3]
    print(i['id']); k=np.where(w>=0,C[w].astype(int)@[65536,256,1],-1)
    for c in np.unique(k[k>=0]):
        m=cv2.erode((k==c).astype('u1'),np.ones((5,5)))>0
        if m.sum()<150: m=(k==c)
        if m.sum()>150:
            L=lambda q:np.median(q[m],0)[::-1].astype(int).tolist(); n=N[w[m]]; print((c>>16,c>>8&255,c&255),int(m.sum()),'photo',L(ph),'model',L(mo),'dE',round(float(S.difference(S.lab(np.median(ph[m],0)),S.lab(np.median(mo[m],0)))[0]),1),'up %.0f%%'%(100*(n[:,1]>.7).mean()))
