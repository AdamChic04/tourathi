import cams as M,numpy as np,pickle,cv2
p=pickle.load(open('cams2.pkl','rb')); C,X,g=M.unpack(p); T=M.res(p,True); A=[]
from build import *
