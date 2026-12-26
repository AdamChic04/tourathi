from meas import *
m=M()
def hit(k,p,z):
    i=m.I[k]; n=i.camera.cam_from_img(np.array(p,float)); W=i.cam_from_world().matrix(); d=(W[:,:3].T@np.r_[n,1])@m.A.T; c=m.cam(k); return c+d*(z-c[2])/d[2]
print('pilasters 17',[hit(17,(x,1105),.56).round(3)[:2].tolist() for x in(279,661,1037,1437,1819)])
print('pilasters 30',[hit(30,(x,890),.56).round(3)[:2].tolist() for x in(346,676,990,1325,1637)])
print('basin crown top',[hit(17,p,.59).round(3).tolist() for p in((661,1037),(1037,1042),(1437,1038))], 'crown bottom',hit(17,(1037,1090),.57).round(3),'base mould top',hit(17,(500,1185),.57).round(3), hit(30,(1100,975),.57).round(3),'base bottom',hit(30,(1500,1062),.6).round(3))
print('bowl rim edges 30',hit(30,(778,1022),.845).round(3),hit(30,(1217,1022),.845).round(3)); print('niche holes',[hit(17,p,-.85).round(3).tolist() for p in((1053,972),(833,960),(1236,958))])
for k,top,base in((30,(180,545),(100,1165)),(17,(160,715),(90,1235))): print('small L',k,hit(k,top,.79).round(3),hit(k,base,.79).round(3))
print('small R 51',hit(51,(1604,1030),.79).round(3),hit(51,(1623,1283),.79).round(3),'width',hit(51,(1650,1100),.79)[0]-hit(51,(1558,1100),.79)[0])
print('small L 51',hit(51,(456,926),.79).round(3),hit(51,(444,1290),.79).round(3),'width',hit(51,(499,1050),.79)[0]-hit(51,(413,1050),.79)[0])
