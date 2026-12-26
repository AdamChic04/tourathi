import sys,json,numpy as np,cv2
sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import build_treasury as b
src=open(b.__file__,encoding='utf8').read()
# get where at 1x: rerun stone() with a hook
ns=dict(b.__dict__); code=src.replace("    big = cv2.resize(where, None","    global WHERE; WHERE = where\n    big = cv2.resize(where, None")
exec(compile(code.split("if __name__")[0],b.__file__,'exec'),ns)
scan=ns['Scan'](); x0,y0,x1,y1=ns['FRAME']
paint=cv2.cvtColor(cv2.imdecode(np.fromfile(ns['IN']/'paint.webp',np.uint8),1),cv2.COLOR_BGR2RGB)[y0:y1,x0:x1].copy()
ns['stone'](scan,paint); np.save(sys.argv[1],ns['WHERE'])
