from unroll import *
rng=lambda k:np.percentile(G[k],[2,50,98],axis=0).round(3).T.tolist()
# columns: angular histogram of points standing in front of the wall
for name,lo,hi in(('lower columns',-.7,-.1),('lower entab',-.07,.08),('lower cornice',.08,.24),('pedestals',.23,.34),('upper blocks',.86,1.2)):
    k=(rad>.55)&(rad<.965)&(G[:,1]>lo)&(G[:,1]<hi)&(np.abs(th)<88); h,e=np.histogram(th[k],np.arange(-88,89,4)); print(name,k.sum(),'rad pct',np.percentile(rad[k],[2,10,25,50]).round(3)); print('  ',[(int(a),int(b)) for a,b in zip(e+2,h) if b>3])
def vh(k,b=.04): h,e=np.histogram(G[k][:,1],np.arange(-1.6,1.7,b)); return [(round(float(a+b/2),2),int(c)) for a,c in zip(e,h) if c>2]
x,y,z=G.T
for s in(-1,1):
    f=(np.abs(x*s-1.1)<.2)&(np.abs(z)<.03); print('inner anta front',s,'x',np.percentile(x[f],[1,50,99]).round(3),'y',np.percentile(y[f],[1,99]).round(3))
    o=(x*s>1.75)&(np.abs(z)<.06)&(x*s<2.6); print('outer anta',s,o.sum(),'x',np.percentile(x[o],[2,10,50,90,98]).round(3))
    w=(x*s>1.25)&(x*s<1.85)&(z<-.06)&(z>-.4); hz,e=np.histogram(z[w],np.arange(-.4,.0,.02)); print('wing z',[(round(float(a),2),int(b)) for a,b in zip(e,hz) if b>4])
b=(z>.5)&(z<.66)&(np.abs(x)<1.3); print('basin y',vh(b),'x',np.percentile(x[(z>.5)&(z<.62)],[1,99]).round(2))
for nm,a in(('step',(.66,.74)),('bowl',(.74,1.2)),('small col',(.7,1.05))):
    k=(z>a[0])&(z<a[1])&((np.abs(x)<.4) if nm!='small col' else (np.abs(np.abs(x)-1.1)<.2)); print(nm,k.sum(),rng(k),vh(k)[:40])
k=(z>1.6)&(z<2.3); print('porch',k.sum()); 
for s in(-1,1):
  for q in(1.2,2.0):
    j=k&(np.abs(x*s-q)<.4); print(s,q,j.sum(),rng(j) if j.sum()>5 else '')
