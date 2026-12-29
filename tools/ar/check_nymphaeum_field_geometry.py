import numpy as np
from scipy.optimize import least_squares
# Hand digitized shaft front-face corners in two views, 600x800 images
# 4 corners per pier: top-left, top-right, bottom-left, bottom-right
world=np.array([[-6.38,9.64],[-5.39,9.64],[-6.38,.77],[-5.39,.77],[5.39,9.86],[6.38,9.86],[5.39,1.03],[6.38,1.03]])
observations={
'3':[[120,174],[151,175],[64,459],[105,453],[467,192],[503,190],[537,450],[579,445]],
'4':[[175,184],[205,193],[148,447],[195,451],[411,289],[429,283],[447,452],[468,451]]
}
# Verify shape without changing the world scale; project a known plane.
def fit(uv):
  X=np.column_stack([world,np.ones(8)])
  A=[]
  for p,(u,v) in zip(X,uv):
    A.extend([np.r_[p,np.zeros(3),-u*p],np.r_[np.zeros(3),p,-v*p]])
  _,_,V=np.linalg.svd(A)
  h=V[-1]/V[-1,-1]
  def project(h):
    q=X@np.r_[h,1].reshape(3,3).T
    return q[:,:2]/q[:,2:]
  h=least_squares(lambda h:(project(h)-uv).ravel(),h[:8]).x
  diff=np.linalg.norm(project(h)-uv,axis=1)
  return {'rms_px':float(np.sqrt(np.mean(diff**2))),'max_px':float(diff.max()),'corners_px':np.round(project(h),1).tolist()}
import json
print(json.dumps({'plane_m':world.tolist(),'views':{k:{'observations_px':v,**fit(np.array(v))} for k,v in observations.items()}},indent=2))
