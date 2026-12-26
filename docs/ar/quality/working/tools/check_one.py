"""python -X utf8 check_one.py <id>   surfaces of the project's CURRENT model that are only seen from behind, and the measured faults"""
import json,sys,time
import geo_inverted as I, mesh_check as M
P='C:/Users/ahmad/StudioProjects/tourathi'; I.R=P
if __name__=='__main__':
    t=time.time(); id=sys.argv[1]
    e=next(x for x in json.load(open(P+'/assets/ar/catalog.json',encoding='utf8'))['experiences'] if x['id']==id); s=json.load(open(P+'/tools/ar/gallery_views.json',encoding='utf8'))
    r=I.one((e,s)); print('seen only from behind, m2:',r[1])
    for x in r[3]:
        if x['amount']>.3: print('  at',x['at'],'area',x['amount'],x['colour'],'normal',x['normal'])
    print(round(time.time()-t),'s')
