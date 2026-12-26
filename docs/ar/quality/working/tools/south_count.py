"""python south_count.py build_xxx : triangles per function of a script (detailed level)"""
import sys; sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import importlib, church
m=importlib.import_module(sys.argv[1]); T={}
def n(mesh): return sum(len(f) for f in (getattr(mesh,'f',None) or getattr(mesh,'faces',None) or getattr(mesh,'i',[])))
def wrap(name,f):
    def g(mesh,*a,**k):
        b=n(mesh); r=f(mesh,*a,**k); T[name]=T.get(name,0)+n(mesh)-b; return r
    return g
for k,v in list(vars(m).items()):
    if callable(v) and hasattr(v,'__code__') and v.__code__.co_varnames[:1]==('mesh',) and k not in('finish','build'): setattr(m,k,wrap(k,v))
m.build(0)
for k,v in sorted(T.items(),key=lambda x:-x[1])[:22]: print(v,k)
