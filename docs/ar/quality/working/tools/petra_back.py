import sys,json,math,numpy as np,geo_inverted as I,mesh_check as M
P='C:/Users/ahmad/StudioProjects/tourathi'; id=sys.argv[1]
e=next(x for x in json.load(open(P+'/assets/ar/catalog.json',encoding='utf8'))['experiences'] if x['id']==id); s=json.load(open(P+'/tools/ar/gallery_views.json',encoding='utf8'))
v,n,c,f=M.read_glb(f"{P}/assets/ar/{id}/model.glb")[0]; f=f[c[f[:,0],3]>=30]; q=v[c[:,3]>=80]; lo,hi=q.min(0),q.max(0); V,_=M.places(e,lo,hi,s); mid,D=(lo+hi)/2,float(np.linalg.norm(hi-lo))
eyes=[V[0],V[3],V[5]]
for i in range(12):
    t=math.radians(i*30+8); eyes.append((mid+np.array([math.sin(t),(.1,.45,.9)[i%3],math.cos(t)])*D*.75,mid,50))
F=np.zeros(len(f));B=np.zeros(len(f)); keep=[]
for (eye,t,fov) in eyes:
    cam=M.Camera(eye,t,fov,(700,500)); d,i,b,_=M.draw(cam,v,f); h=i>=0; np.add.at(F,i[h&~b],1); np.add.at(B,i[h&b],1); keep.append((eye,i,b))
bad=(B>3)&(F<.05*B)&(c[f[:,0],3]>=80); t=v[f]; area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
for k in np.where(bad)[0][np.argsort(-area[bad])][:12]:
    print(k,round(area[k],2),t[k].round(2).tolist(),c[f[k,0]].tolist(),[(np.round(e_,1).tolist(),int(((i==k)&b).sum())) for e_,i,b in keep if ((i==k)&b).any()])
