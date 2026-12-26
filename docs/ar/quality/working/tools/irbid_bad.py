"""irbid_bad.py <id>: every surface seen only from behind, one by one"""
import json,sys,numpy as np
import geo_inverted as I, mesh_check as M
P='C:/Users/ahmad/StudioProjects/tourathi'; I.R=P
g=M.groups
def show(p,a,info,*r):
    o=np.argsort(-a)
    for k in o[:14]: print(p[k].round(2).tolist(),round(float(a[k]),2),info([k]))
    return g(p,a,info,*r)
M.groups=show
e=next(x for x in json.load(open(P+'/assets/ar/catalog.json',encoding='utf8'))['experiences'] if x['id']==sys.argv[1]); s=json.load(open(P+'/tools/ar/gallery_views.json',encoding='utf8'))
print(I.one((e,s))[1])
