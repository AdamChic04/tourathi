"""simulation_match.fit for one id, but the ground of the model (alpha 40) hides what lies under the floor, as in the app."""
import sys; sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import numpy as np, photo_edges as pe, simulation_match as S
real=pe.glb; vis=pe.visible; ras=pe.raster; keep={}
def glb(id,k=(255,)):
    V,F,N=real(id,(255,)); _,G,H=real(id,(40,)); keep.update(F=np.concatenate([F,G]),N=np.concatenate([N,H]),n=len(F)); return V,F,N
def raster(V,F,*a,**k): return ras(V,keep['F'],*a,**k)
def visible(E,N,*a,**k): return vis(E,keep['N'],*a,**k)
pe.glb,pe.raster,pe.visible=glb,raster,visible
i=S.sites('sm/poses')['petra-great-temple']; print('new camera',S.fit(i)); print('old camera',S.fit(S.sites()['petra-great-temple']))
