"""Numeric proof of the faults in ArScene / Tracking / Registration (ports of the Kotlin classes, same constants).  python -X utf8 tr_filter.py"""
import numpy as np
from math import *
wrap=lambda a:(a+pi)%(2*pi)-pi
class PL:
    def __init__(s,yaw,x,y,z): s.yaw,s.x,s.y,s.z=yaw,x,y,z
    def w(s,l): c,n=cos(s.yaw),sin(s.yaw); return np.array([c*l[0]+n*l[2]+s.x,l[1]+s.y,-n*l[0]+c*l[2]+s.z])
    def then(s,o): v=s.w((o.x,o.y,o.z)); return PL(wrap(s.yaw+o.yaw),*v)
    def rel(s,b):   # s^-1 * b
        c,n=cos(s.yaw),sin(s.yaw); dx,dz=b.x-s.x,b.z-s.z; return PL(wrap(b.yaw-s.yaw),c*dx-n*dz,b.y-s.y,n*dx+c*dz)
def smooth(cur,t,dt=1/30):
    if cur is None: return t
    turn=wrap(t.yaw-cur.yaw)
    if sqrt((t.x-cur.x)**2+(t.y-cur.y)**2+(t.z-cur.z)**2)>1 or abs(turn)>radians(5): return t
    k=1-exp(-dt/.35); return PL(wrap(cur.yaw+k*turn),cur.x+k*(t.x-cur.x),cur.y+k*(t.y-cur.y),cur.z+k*(t.z-cur.z))
def A():
    print('A. ARCore renumbers its world (camera and anchors move together; the visitor should see nothing). Error on screen with PlacementSmoother in world coordinates:')
    for shift,turn in((.3,0),(.9,0),(.3,1.),(0.,2.),(0.,4.9)):
        mon=PL(.4,2,0,-25); cam=PL(0,0,1.5,0); J=PL(radians(turn),shift,0,0); cur=None; out=[]
        for i in range(90):
            if i==10: mon,cam=J.then(mon),J.then(cam)
            cur=smooth(cur,mon); a=cam.rel(mon).w((0,5,0)); b=cam.rel(cur).w((0,5,0)); out.append(np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))
        n=sum(o>.1 for o in out[10:])/30; print(f'   shift {shift} m, turn {turn} deg, building 25 m away: wrong by up to {max(out):.2f} deg = {25*radians(max(out)):.2f} m, visible slide for {n:.1f} s')
class Filter:
    def __init__(s,m,d): s.m,s.d,s.riv=m*m,d*d,[]
    def walk(s,d): s.m+=.002*d; s.d+=.004*d
    def update(s,t,now,fix,sm,sd):
        d=fix-now; away=np.linalg.norm(d[:3]); r=max(sm,.03)**2; q=max(sd,.05)**2; lim=3.5*sqrt(s.m+r)+.1; lt=3.5*sqrt(s.d+q)+.3
        if away<=lim and abs(d[3])<=lt:
            k=s.m/(s.m+r); kt=s.d/(s.d+q); s.m*=1-k; s.d*=1-kt; s.riv=[]; return now+np.r_[k*d[:3],kt*d[3]],'USED'
        s.riv=[x for x in s.riv+[(t,d)] if t-x[0]<=12]; a=[x[1] for x in s.riv if np.linalg.norm(x[1][:3]-d[:3])<3*sm+.4 and abs(x[1][3]-d[3])<3*sd+1]
        if len(a)<3: return now,'IGNORED'
        s.m,s.d,s.riv=max(sm,.1)**2,max(sd,.3)**2,[]; return now+np.mean(a,0),'MOVED'
class Better(Filter):
    """Proposed: time noise, a floor, and widening when three looks in a row point the same way."""
    def update(s,t,now,fix,sm,sd):
        s.m=max(s.m+.0004*2.5,.05**2); s.d=max(s.d+.001*2.5,.1**2); s.run=getattr(s,'run',[]); s.run=(s.run+[(fix-now)/np.r_[[max(sm,.03)]*3,max(sd,.05)]])[-3:]
        if len(s.run)==3:
            m=np.mean(s.run,0)
            if np.linalg.norm(m[:3])*sqrt(3)>3.4: s.m=max(s.m,np.linalg.norm((fix-now)[:3])**2/3); s.run=[]
            elif abs(m[3])*sqrt(3)>3: s.d=max(s.d,(fix-now)[3]**2/2)
        return super().update(t,now,fix,sm,sd)
def B():
    print('B. A visitor looks at the monument for a while, then ARCore slips (after a loss, a relocalisation or a scale correction). Looks every 2.5 s, 1 sigma .15 m per axis / .3 deg:')
    for before in(5,20,60):
        for slip in(.3,.5):
            for K in(Filter,Better):
                T=[];E=[];rng=np.random.default_rng(1)
                for _ in range(200):
                    f=K(.26,.3); now=np.zeros(4); t=0; noise=lambda:np.r_[rng.normal(size=3)*.15,rng.normal()*.3]
                    for _ in range(before): t+=2.5; now,_o=f.update(t,now,noise(),.26,.3)
                    E.append(np.linalg.norm(now[:3])); a=rng.normal(size=3); now=now+np.r_[slip*a/np.linalg.norm(a),0]; n=0
                    while np.linalg.norm(now[:3])>.6*slip and n<200: t+=2.5; n+=1; now,_o=f.update(t,now,noise(),.26,.3)
                    T.append(n*2.5)
                print(f'   {before} looks, slip {slip} m, {"as shipped" if K is Filter else "proposed  "}: steady error {np.median(E):.2f} m; {np.median(T):.0f} s (9 in 10: {np.percentile(T,90):.0f} s) until 40% of the slip is gone')
def C():
    print('C. Guided monuments: nothing corrects drift there, and the text "Aligned, usually to within X cm" keeps the number of the moment of marking:')
    for d in(20,40,60): print(f'   after {d} m: 1% drift = {.01*d:.1f} m, 2% = {.02*d:.1f} m; the filter itself already expects 1 sigma {sqrt(.002*d):.2f} m but never tells anyone')
def J():
    print('H. Marking averages 10 *drawn* pictures, not 10 camera pictures (LATEST_CAMERA_IMAGE returns the same frame again). Assumed (not measured) hand: sway .35 deg at .3-1.5 Hz, tremor .12 deg at 6-11 Hz, tap jolt .5 deg dying out in 120 ms:')
    rng=np.random.default_rng(3)
    for name,hz,n,wait in(('60 Hz screen, as shipped',60,10,0),('120 Hz screen, as shipped',120,10,0),('proposed: the last 8 camera pictures BEFORE the tap',30,8,-8/30)):
        E=[];ok=0
        for _ in range(4000):
            t=wait+np.floor(np.arange(n)/hz*30)/30; a=np.zeros(n)
            for amp,lo,hi in((.35,.3,1.5),(.12,6,11)): f,p=rng.uniform(lo,hi),rng.uniform(0,2*pi); a+=amp*(np.sin(2*pi*f*t+p)-(sin(p) if amp>.2 else 0))
            a+=np.where(t>=0,rng.normal()*.5*np.exp(-np.maximum(t,0)/.12)*np.cos(2*pi*7*t),0); m=a.mean(); ok+=np.abs(a-a.mean()).max()<.573; E.append(m)
        print(f'   {name}: {len(set(np.floor(np.arange(n)/hz*30)))} different pictures, 1 sigma {np.std(E):.2f} deg, accepted {ok/40:.0f}%')
def D():
    print('D. walked() adds every little movement of the hand. Standing still for 3 minutes at 30 frames a second:')
    for mm in(1,2,4): d=180*30*mm/1000*1.25; print(f'   {mm} mm of tremor per frame: counts {d:.0f} m walked, {sqrt(.002*d):.2f} m and {sqrt(.004*d):.2f} deg of invented uncertainty; with a 0.25 m dead band: 0')
def G():
    print('E. agree(): two first recognitions count as the same place although they are this far apart:')
    for s in(.1,.5,1.,1.49): print(f'   stated 1 sigma {s} m and {min(5,s*3):.1f} deg each -> up to {.5+4*s:.1f} m and {1.5+4*min(5,s*3):.1f} deg apart')
def H():
    print('F. Lost before a phone call (pocket), call of 2 min, clock elapsedRealtime: AlignmentMonitor.lostAt is 2 min old in the first frame after the call -> REALIGN at once; with a map ArScene line 229 clears a good alignment before ARCore can find its place again. Needed: 45 s of *running* time.')
def I():
    print('G. A recognition takes 0.3 to 1.5 s on a worker. If the world is renumbered meanwhile (turn 1 deg, shift .3 m) and the building is 25 m away, the fix is wrong by %.2f m; the filter limit with 1 sigma .1/.26 m is %.2f m, so it is USED.'%(np.linalg.norm(PL(radians(1),.3,0,0).then(PL(.4,2,0,-25)).w((0,0,0))-PL(.4,2,0,-25).w((0,0,0))),3.5*hypot(.1,.26)+.1))
A();B();C();D();G();H();I();J()
