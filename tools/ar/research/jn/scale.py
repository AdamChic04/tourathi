from meas import *
m=M()
def ray(k,p):
    i=m.I[k]; n=i.camera.cam_from_img(np.array(p,float)); W=i.cam_from_world().matrix(); d=W[:,:3].T@np.r_[n,1]; return m.cam(k),(d@m.A.T)
out=[]
for k,h,f,n,extra in[(13,(747,1019),(725,1364),'man A',.02),(13,(809,1014),(820,1366),'man B',.02),(51,(897,1134),(888,1305),'cap, leaning',.02),(51,(981,1135),(985,1307),'hat woman',.05),(3,(548,897),(553,1128),'hat man',.09),(5,(389,839),(396,969),'cap man',.03),(5,(636,845),(640,980),'woman',.01),(5,(716,829),(722,978),'hat woman',.09)]:
  r=[]
  for lev in(-1.255,-1.285):
    c,d=ray(k,f); P=c+d*(lev-c[1])/d[1]; c,e=ray(k,h); # vertical line above P closest to head ray
    t=((P[0]-c[0])*e[0]+(P[2]-c[2])*e[2])/(e[0]**2+e[2]**2); H=(c+e*t)[1]-lev; r.append(H)
  out.append((np.mean(r),extra)); print(k,n,'at x,z',P[[0,2]].round(2),'height R',np.round(r,4),'-> R(m) if 1.70 tall',round((1.70+extra)/np.mean(r),2))
v=np.array([(1.70+e)/h for h,e in out]); print('R from people: mean',v.mean().round(2),'median',np.median(v).round(2),'se',(v.std(ddof=1)/len(v)**.5).round(2))
print('Published: recess dia 8.8 ->4.4 | height 10 (floor->anta top 2.0R) ->',10/2.0,'| 12 m from paving 2.43R ->',round(12/2.43,2),'| porch 13 m (2.24R) ->',round(13/2.24,2),'| porch 10 m in front of wings (2.0R+.18) ->',round(10/2.0,2),round(10/2.18,2),'| length 23.5 (4.0R)->',23.5/4.0,'22->',5.5,'| OSM 22.1 ->',5.5)
