"""Where a photo point lies on a known plane of the model, and back."""
import json,sys,numpy as np
sys.path.insert(0,'C:/Users/ahmad/StudioProjects/tourathi/tools/ar')
import simulation_match as S
PO='C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/sm/poses'
class Cam:
    def __init__(s,id,pose=None):
        k=pose or S.sites(PO)[id]; s.h=k['height']; s.f=k['focal']; s.M=np.array(k['view'],float).reshape(4,4).T; s.eye=-s.M[:3,:3].T@s.M[:3,3]
    def px(s,P):
        c=np.c_[np.atleast_2d(np.array(P,float)),np.ones(len(np.atleast_2d(P)))]@s.M.T
        return np.stack([640-s.f*c[:,0]/c[:,2],s.h/2+s.f*c[:,1]/c[:,2]],1).round(1)
    def on(s,x,y,axis,value):
        d=s.M[:3,:3].T@np.array([(x-640)/s.f,(s.h/2-y)/s.f,-1.]); return (s.eye+d*(value-s.eye[axis])/d[axis]).round(2)
