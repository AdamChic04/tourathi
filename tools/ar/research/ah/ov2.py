import pickle,json,cv2,numpy as np,sys
C=pickle.load(open('allcams.pkl','rb')); V=[]
for k in map(int,sys.argv[2:]):
    c=C[k]; im=cv2.imread(f'ph/{k:03d}.jpg'); w=490; s=w/im.shape[1]; h=round(im.shape[0]*s); K=np.array([[c['f'],0,c['cx']],[0,c['f'],c['cy']],[0,0,1.]]); im=cv2.undistort(im,K,np.array([c['r'],0,0,0.])); cv2.imwrite(f'www/u{k}.jpg',cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA))
    R=np.diag([1,-1,-1])@c['R']; M=np.eye(4); M[:3,:3]=R; M[:3,3]=-R@c['c']; V.append(dict(w=w,h=h,k=[c['f']*s,c['cx']*s,c['cy']*s],view=M.T.ravel().tolist(),sun=[.45,.75,.5],photo=f'u{k}.jpg',opacity=float(sys.argv[1]),min=.2)); print(k,c['c'].round(1),round(c['f']/max(c['w'],c['h']),2))
json.dump(V,open('views.json','w'))
