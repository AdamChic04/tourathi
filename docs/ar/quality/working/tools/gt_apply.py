import sys,json; sys.path.insert(0,'qa/tools'); from gt_solve import *
p=least_squares(res,np.zeros(7),args=(0,),loss='soft_l1',x_scale=[1,1,1,.02,.02,.02,.02]).x; M=mat(p); f=I['focal']
from scipy.optimize import brentq
for x,t in ((-3.6,361.7),(3.6,355.7)): print('inner',x,'stands to',round(brentq(lambda y:top(M,f,x,-8.8,.75,y)-t,1,5),2))
Rt=M[:3,:3].T; e=R.from_matrix(Rt).as_euler('YXZ'); cam=[*np.linalg.inv(M)[:3,3],*e]
cam=[round(float(v),5) for v in cam]; assert abs(np.array(S.view_from(cam)).reshape(-1)-M.T.ravel()).max()<2e-3 or print('order?',S.view_from(cam)); print('camera',cam)
J={'height':852,'focal':f,'view':[round(float(v),6) for v in M.T.ravel()],'camera':cam}
json.dump(J,open('sm/poses/petra-great-temple.json','w'),indent=1)
# marks of the demo: the four stumps at the floor, in 1280 pixels
print('columns now in demo',[round(x/3,1) for x in (1517,1831,2323,2705)],'new',[px((x,0,0),M,f).round(1).tolist() for x in X])
J=np.array([(res(p+np.eye(7)[k]*1e-4,0)-res(p,0))/1e-4 for k in range(6)]).T; print('uncertainty',np.sqrt(np.diag(np.linalg.inv(J.T@J))).round(3))
