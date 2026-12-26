import numpy as np,cv2
from scipy.optimize import least_squares
T=np.load('top.npz'); q0=np.load('q.npy'); B=np.array([[0,0,1],[0,1,0],[-1,0,0.]]); q=q0@B.T   # x right for visitor, z towards visitor
px=lambda x,y:((y-550)/230,-(x-700)/230)   # image -> (x,z)
# surfaces: name, axis, value, span box
S=dict(east=(0,px(0,375)[0],(px(870,0)[1],px(590,0)[1])),doorL=(2,px(684,0)[1],(px(0,395)[0],px(0,498)[0])),doorR=(2,px(684,0)[1],(px(0,555)[0],px(0,655)[0])),antaE=(2,px(580,0)[1],(px(0,376)[0],px(0,392)[0])),antaW=(2,px(580,0)[1],(px(0,658)[0],px(0,675)[0])),westin=(0,px(0,661)[0],(px(675,0)[1],px(595,0)[1])),westout=(0,px(0,676)[0],(px(600,0)[1],px(582,0)[1])),eastin=(0,px(0,391)[0],(px(675,0)[1],px(595,0)[1])))
R=lambda w:cv2.Rodrigues(np.float64(w))[0]; w=np.zeros(3); V={k:s[1] for k,s in S.items()}
for it in range(6):
    p=q@R(w).T; M={}
    for k,(ax,_,(lo,hi)) in S.items():
        o=2-ax; M[k]=(np.abs(p[:,ax]-V[k])<(.02 if it<2 else .008))&(p[:,o]>lo)&(p[:,o]<hi)
    use=[k for k in S if k in('east','doorL','doorR','westin','eastin')]
    f=lambda u:np.concatenate([((q[M[k]]@R(u[:3]).T)[:,S[k][0]]-u[3+i])/np.sqrt(M[k].sum()/300) for i,k in enumerate(use)])
    o=least_squares(f,np.r_[w,[V[k] for k in use]],loss='soft_l1',f_scale=.002); w=o.x[:3]
    for i,k in enumerate(use): V[k]=o.x[3+i]
    p=q@R(w).T
    for k in S:
        if k not in use: V[k]=np.median(p[M[k]][:,S[k][0]])
print({k:(round(v,4),int(M[k].sum()),round(float(np.std(p[M[k]][:,S[k][0]])),4)) for k,v in V.items()},'turn',np.degrees(w).round(2))
# scale: overall width across the front piers 27.90 m (published)
W=np.median(p[M['westout']][:,0])
east=p[(np.abs(p[:,0]-V['east'])<.02)&(p[:,2]>V['antaE']-.09)&(p[:,2]<V['antaE']+.01)][:,0]; print('east anta outer',np.median(east).round(4),len(east),'wall',V['east'])
E=np.median(east); k=27.90/(W-E); print('metres per unit',k,'inner width',(V['westin']-V['eastin'])*k,'porch depth',(V['antaE']-V['doorL'])*k,(V['antaW']-V['doorR'])*k,'door wall two halves differ',(V['doorL']-V['doorR'])*k)
x0=(W+E)/2; A=R(w)@B@T['A']; np.savez('fr2.npz',A=A,c=T['c'],s=T['s'],k=k,x0=x0,anta=(V['antaE']+V['antaW'])/2)
m=(p-[x0,0,(V['antaE']+V['antaW'])/2])*k; np.save('m.npy',m)
# column stumps, seen from above
Z=np.zeros((700,1500,3),np.uint8); sel=(np.abs(m[:,0])<16)&(m[:,2]>-11)&(m[:,2]<4)
h=m[sel][:,1]; print('heights',np.percentile(h,[0,1,5,25,50,75,95,99,100]).round(2))
lo=np.percentile(h,1)
for a,b in zip(m[sel],h):
    cv2.circle(Z,(int(750+a[0]*45),int(520+a[2]*45)),1,tuple(int(v) for v in cv2.applyColorMap(np.uint8([[np.clip((b-lo)/8,0,1)*255]]),20)[0,0]),-1)
for x in range(-16,17,2): cv2.putText(Z,str(x),(int(750+x*45)-8,12),0,.4,(255,255,255),1); cv2.line(Z,(750+x*45,16),(750+x*45,700),(50,50,50),1)
for z in range(-10,4,2): cv2.putText(Z,str(z),(2,520+z*45),0,.4,(255,255,255),1); cv2.line(Z,(0,520+z*45),(1500,520+z*45),(50,50,50),1)
cv2.imwrite('cols.png',Z)
