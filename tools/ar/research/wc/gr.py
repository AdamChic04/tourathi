import cv2,sys
def crop(k,a,b,x,y,w,o,st=100):
    i=cv2.imread(f'ph/{k}.jpg')[b:y,a:x]; s=w/i.shape[1]; i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for g in range((a//st+1)*st,x,st): cv2.line(i,(int((g-a)*s),0),(int((g-a)*s),i.shape[0]),(0,255,255),1); cv2.putText(i,str(g),(int((g-a)*s)+2,12),0,.45,(0,255,255),1)
    for g in range((b//st+1)*st,y,st): cv2.line(i,(0,int((g-b)*s)),(i.shape[1],int((g-b)*s)),(0,255,0),1); cv2.putText(i,str(g),(2,int((g-b)*s)-2),0,.45,(0,255,0),1)
    cv2.imwrite(o,i)
if __name__=='__main__': a=sys.argv; crop(a[1],*map(int,a[2:7]),a[7],int(a[8]) if len(a)>8 else 100)
