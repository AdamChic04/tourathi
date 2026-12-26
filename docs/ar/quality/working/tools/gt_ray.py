import json,numpy as np
J=json.load(open('sm/poses/petra-great-temple.json')); M=np.array(J['view']).reshape(4,4).T; f=J['focal']; eye=-M[:3,:3].T@M[:3,3]
def on(x,y,ax,v):
    d=M[:3,:3].T@np.array([(x-640)/f,(426-y)/f,-1.]); return (eye+d*(v-eye[ax])/d[ax]).round(2)
def px(p):
    q=M@np.array([*p,1.]); return [round(640+f*q[0]/-q[2],1),round(426-f*q[1]/-q[2],1)]
if __name__=='__main__':
    for n,x,y in (('east wall front corner L',472,337),('E front corner R',499,327),('E lit strip corner',521,331),('E lit top far end',545,340),('E lit far end low',549,362),
        ('2nd wall front L',549,354),('2nd front corner',564,354),('2nd far end',592,362),('drum L top',640,358.5),('drum L right',647,365),('drum R top',876,351),('drum R left',869,360)):
        print(f'{n:26}',(x,y),*(f'x={v}:{on(x,y,0,v)[1:]}' for v in (-14.2,-12.96,-12.34,-9.2,-8.8,-8.2,8.2,8.8) if -48<on(x,y,0,v)[2]<2))
    print('drums on the rear row',on(638,358.5,2,-37.4),on(876,351,2,-37.4))
    for n,x,y in (('W pier L',965,340),('W pier R',1040,345),('W pier corner',1000,335),('pier foot',985,385)):
        print(n,*(f'x={v}:{on(x,y,0,v)[1:]}' for v in (12.34,12.96,13.6,14.2)),'z-6',on(x,y,2,-6),'z-12',on(x,y,2,-12))
    print('---'); 
    for n,x,y,ax,v in (('wall between side columns',640,376,0,-8.38),('same, right',655,376,0,-8.38),('side drum',638,358.5,0,-8.3),('back col 4 top',876,350,2,-36.8),('dark pier L',826,351,2,-36.8),('dark pier R',834,351,2,-36.8),('W corner top',1000,337,2,-6),('W left bottom edge top',992,341,0,12.34),('W right shoulder',1012,349,2,-6),('W stones right',1040,346,2,-6),('E1',499,327,0,-12.34),('E2',521,331,0,-12.34),('E3',545,340,0,-12.34),('E4',564,354,0,-12.34),('E5',592,362,0,-12.34)): print(n,on(x,y,ax,v))
