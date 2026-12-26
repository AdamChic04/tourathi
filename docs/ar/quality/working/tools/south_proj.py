import json,sys,numpy as np
"""proj(id) -> function world->pixel (1280 wide)"""
SM='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/'
def load(i):
    p=json.load(open(SM+f'poses/{i}.json',encoding='utf8')); V=np.array(p['view']).reshape(4,4).T
    def f(x,y,z):
        c=V@[x,y,z,1]; return (640+p['focal']*c[0]/-c[2], p['height']/2-p['focal']*c[1]/-c[2], -c[2])
    return f,p
if __name__=='__main__':
    f,p=load('aqaba-wadi-ramm-temple-of-allat')
    for z in (0,2.95,5.9,8.9,11.9):
        for x in (-5,-1.7,1.7,5):
            if abs(x)<5 and 0<z<11.9: continue
            print(x,z,[tuple(round(v) for v in f(x,y,z)[:2]) for y in (0,.5,1,1.5,2,2.5,3)] if f(x,0,z)[2]>.3 else 'behind')
