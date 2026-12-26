from unroll import *
# show the paving band (feet to 2.0 R-units*?) of far photos with coordinates
T=[]
for k in(3,13,19,48,50,54,59,71,39,51,2,4,5,23,45,55,68):
    im=cv2.imread(f'ph/{k:03d}.jpg'); H,W=im.shape[:2]; p=[m.px(k,np.array([x,y,z])) for x in(-1.3,0,1.3) for y in(-1.27,-.7) for z in(.9,1.9) if m.cam(k)[2]>z+.2]
    if not p: continue
    ys_=[q[1] for q in p]; a,b=int(max(0,min(ys_)-40)),int(min(H,max(ys_)+60)); 
    if b-a<60: continue
    c=im[a:b]; 
    for x in range(0,W,200): cv2.putText(c,str(x),(x,14),0,.5,(0,0,255),1); cv2.line(c,(x,0),(x,8),(0,0,255),1)
    for y in range((a//100+1)*100,b,100): cv2.putText(c,str(y),(0,y-a),0,.5,(0,255,255),1); cv2.line(c,(0,y-a),(10,y-a),(0,255,255),1)
    cv2.putText(c,f'#{k}',(60,40),0,1,(0,0,255),2); s=950/W; T.append(cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)); print(k,m.cam(k).round(2))
rows=[];
for i in range(0,len(T),2):
    r=T[i:i+2]; h=max(t.shape[0] for t in r); rows.append(np.hstack([cv2.copyMakeBorder(t,0,h-t.shape[0],0,950-t.shape[1],cv2.BORDER_CONSTANT) for t in r]+([np.zeros((h,950,3),np.uint8)] if len(r)<2 else [])))
o=np.vstack(rows); print(o.shape); cv2.imwrite('ppl.jpg',o)
