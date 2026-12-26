import sys,json; sys.path.insert(0,'qa/shots'); sys.argv=['x']
from gtz import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
C0=np.linalg.inv(M0)[:3,3]; Q0=M0[:3,:3]
def mat(p):
    M=np.eye(4); M[:3,:3]=R.from_rotvec(p[3:6]).as_matrix()@Q0; M[:3,3]=-M[:3,:3]@(C0+p[:3]); return M
def edges(M,f,x,z,r,y):
    C=np.linalg.inv(M)[:3,3]; d=np.array([x-C[0],z-C[2]]); L=np.hypot(*d); d/=L; n=np.array([-d[1],d[0]]); c=(x-d[0]*r*r/L,z-d[1]*r*r/L); q=r*np.sqrt(1-(r/L)**2)
    return [px((c[0]+s*q*n[0],y,c[1]+s*q*n[1]),M,f) for s in (-1,1)]
def top(M,f,x,z,r,y): return min(px((x+r*np.cos(a),y,z+r*np.sin(a)),M,f)[1] for a in np.linspace(0,6.283,60))
# x, z, left, right edge, height of the edge reading, photo top (None = height not published)
COL=[(-8.56,0,491.5,522.4,1.7,343.9),(-3.53,0,593.0,627.3,1.7,343.0),(3.53,0,756.7,793.3,1.7,334.7),(8.56,0,882.7,922.3,1.7,327.6)]
INN=[(-3.6,-8.8,654.0,682.7,1.8),(3.6,-8.8,794.0,823.7,1.8)]
def res(p,free,full=False):
    f=I['focal']*(1+(p[6] if free else 0)); M=mat(p); out=[]
    for x,z,a,b,y,t in COL:
        l,r=edges(M,f,x,z,.75,y); out+=[('stump %+.1f middle'%x,(l[0]+r[0])/2-(a+b)/2,.7),('  width',(r[0]-l[0])-(b-a),2.),('  top',top(M,f,x,z,.75,2.33)-t,2.),]
    for x,z,a,b,y in INN:
        l,r=edges(M,f,x,z,.75,y); out+=[('inner %+.1f middle'%x,(l[0]+r[0])/2-(a+b)/2,2.),('  width',(r[0]-l[0])-(b-a),2.)]
    out+=[('wall end east, right edge',px((-7.82,1.7,-7.79),M,f)[0]-586.3,2.5),('  top',px((-8,2.12,-7.79),M,f)[1]-382.6,2.),('wall end west, right edge',px((9.68,2.5,-7.79),M,f)[0]-936.6,2.5),
          ('stylobate at -3.5',px((-3.53,0,.75),M,f)[1]-401,2.5),('stylobate at 8.6',px((8.56,0,.75),M,f)[1]-395,2.5)]
    for n,q,u,sg in (('east wall start',(-12.34,3,-6.0),499,3),('door side',(-12.34,3,-12.95),548,3),('door other side',(-12.34,3,-15.05),564,3),('west wall start',(12.34,2,-6.0),1000,4)): out.append((n,px(q,M,f)[0]-u,sg))
    out+=[('third side column, right edge',edges(M,f,-8.8,-19.24,.6,5)[1][0]-647,3.),('back column, left edge',edges(M,f,4.905,-37.4,.6,8)[0][0]-869,3.)]
    out.append(('back column 4, top 8.45',top(M,f,4.905,-37.4,.55,8.45)-350.5,4.))
    return out if full else np.array([v/s for _,v,s in out])
if __name__=='__main__':
    for tag,p in [('now',np.zeros(7))]+[('focal '+('free' if fr else 'fixed'),least_squares(res,np.zeros(7),args=(fr,),loss='soft_l1',x_scale=[1,1,1,.02,.02,.02,.02]).x) for fr in (0,1)]:
        M=mat(p); print('==',tag,'camera',np.linalg.inv(M)[:3,3].round(2),'focal',round(I['focal']*(1+p[6]),1),'| '.join(f'{n.strip()} {v:+.1f}' for n,v,_ in res(p,1,True)))
        if tag=='focal fixed': json.dump({'view':M.T.ravel().tolist(),'focal':I['focal'],'height':852},open('qa/tools/gt_new_pose.json','w'))
        print('   inner tops at',[round(top(M,I['focal']*(1+p[6]),x,-8.8,.75,2.6),1) for x in (-3.6,3.6)],'photo 361.7 355.7; west end top',px((8.75,3.52,-7.79),M,I['focal']*(1+p[6]))[1].round(1))
