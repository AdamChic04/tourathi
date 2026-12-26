import json,pickle,numpy as np,cv2,math,datetime as dt
C=pickle.load(open('allcams.pkl','rb')); M={m['k']:m for m in json.load(open('meta.json',encoding='utf8'))}
def sun(t):   # UTC datetime -> bearing, height
    n=(t-dt.datetime(2000,1,1,12)).total_seconds()/86400; L=math.radians((280.46+.9856474*n)%360); g=math.radians((357.528+.9856003*n)%360); lam=L+math.radians(1.915*math.sin(g)+.02*math.sin(2*g)); e=math.radians(23.439)
    ra=math.atan2(math.cos(e)*math.sin(lam),math.cos(lam)); de=math.asin(math.sin(e)*math.sin(lam)); st=math.radians((280.46061837+360.98564736629*n+35.935)%360); H=st-ra; la=math.radians(31.9538)
    h=math.asin(math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(H)); az=math.atan2(-math.cos(de)*math.sin(H),math.sin(de)*math.cos(la)-math.cos(de)*math.sin(la)*math.cos(H)); return math.degrees(az)%360,math.degrees(h)
def lit(k,x,z,y0,y1):
    """bearing-in-model (deg from +z towards +x) of the brightest side of a shaft"""
    c=C[k]; im=cv2.cvtColor(cv2.imread(f'ph/{k:03d}.jpg'),cv2.COLOR_BGR2GRAY).astype(float); A=[];B=[]
    v=c['c']-[x,0,z]; toward=math.atan2(v[0],v[2])
    for a in np.linspace(-65,65,27):
        t=toward+math.radians(a); vals=[]
        for y in np.linspace(y0,y1,30):
            p=c['R']@(np.array([x+.69*math.sin(t),y,z+.69*math.cos(t)])-c['c']); u=c['f']*p[0]/p[2]+c['cx']; w=c['f']*p[1]/p[2]+c['cy']
            if 0<=u<im.shape[1] and 0<=w<im.shape[0]: vals.append(im[int(w),int(u)])
        if len(vals)>10: A.append(t); B.append(np.median(vals))
    if len(A)<20: return 0,0
    A,B=np.array(A),np.array(B); X=np.c_[np.cos(A),np.sin(A),np.ones(len(A))]; q=np.linalg.lstsq(X,(B/255)**2.2,rcond=None)[0]; pk=math.atan2(q[1],q[0]); inside=abs((math.degrees(pk-toward)+180)%360-180)<50; return math.degrees(pk),(B.max()-B.min())*inside
if __name__=="__main__":
  for k in sorted(C):
      d=M[k]['exif'].get('DateTimeOriginal')
      if not d: continue
      try: t=dt.datetime.strptime(d.replace('-',':'),'%Y:%m:%d %H:%M:%S')
      except ValueError: continue
      r=[lit(k,7.32,0,2.5,11),lit(k,2.61,0,2.5,11)]; r=[a for a in r if a[1]>45]
      if len(r)<2 or abs((r[0][0]-r[1][0]+180)%360-180)>15: continue
      off=3 if 3<t.month<11 else 2; az,h=sun(t-dt.timedelta(hours=off))
      if h<8: continue
      m=r[0][0]; print(k,M[k]['author'][:16],d,'sun',round(az),round(h),'lit side',round(m),'=> front faces',round((az+m)%360))
