import cams as M,numpy as np,cv2,pickle
C,X,g=M.unpack(pickle.load(open('cams2.pkl','rb'))); K=M.K
def ray(k,u):
    c=C[K.index(k)]; f=np.exp(c[6]); n=cv2.undistortPoints(np.array([[u]],float),np.array([[f,0,M.SZ[k][0]/2+c[7]],[0,f,M.SZ[k][1]/2+c[8]],[0,0,1]]),np.array([c[9],0,0,0.]))[0,0]; R=cv2.Rodrigues(c[:3])[0]; return -R.T@c[3:6],R.T@np.r_[n,1]
def on(k,u,ax,v): o,d=ray(k,u); return (o+d*((v-o[ax])/d[ax])).round(2)
if __name__=='__main__':
    for k,z,n,u in [(80,.13,'corbel lower L',(300,606)),(80,.13,'corbel lower R',(1000,628)),(80,.13,'corbel top R',(1000,613)),(80,0,'max top',(620,460)),(80,0,'gable stone',(345,438)),(80,0,'end wall bottom',(1019,570)),(80,3.5,'SE TOP',(1300,617)),(80,3.5,'SE hi',(1440,588)),(80,3.5,'SE corner',(1400,617)),(80,3.5,'slit t',(1352,674)),(80,3.5,'slit b',(1352,729)),(80,3.5,'win1 tl',(1182,676)),(80,3.5,'win1 br',(1193,697)),(80,3.5,'W end SE block',(1055,620)),
      (901,.13,'corbel top',(1000,697)),(901,.13,'corbel bot',(1000,709)),(901,0,'W1 lintel top',(757,522)),(901,0,'W2 top',(1040,518)),(901,3.5,'towerL',(268,618)),(901,3.5,'towerR',(495,616)),(901,3.5,'tower edge2',(527,800)),(901,3.5,'SE L',(1805,615)),(901,3.5,'SE R',(2168,680)),(901,3.5,'win',(1995,755)),
      (193,.13,'corbel A2',(1000,365)),(53,-.9,'A1 respond',(1680,700)),(53,-.9,'springL',(412,700)),(53,-.9,'end',(575,450)),(53,-.9,'front rem',(1790,300)),(53,-.9,'A4L',(410,690)),(53,-.9,'A4R',(680,690)),(53,-.9,'A3L',(722,690)),(53,-.9,'A3R',(995,690)),(53,-.9,'A2L',(1040,690)),(53,-.9,'A2R',(1322,690)),(53,-.9,'A1L',(1375,690))]: print(k,n,on(k,u,2,z))
    for n,u in [('nw corner',(80,'x')),]: pass
    for n,u in [('SEcorner',(1400,617)),('NEcorner',(1655,614)),('NE hi',(1645,640)),('apse?',(1470,590))]: print(80,'east wall',n,on(80,u,0,17.5))
    for n,u in [('mould L',(150,812)),('mould R',(1500,820)),('stub top',(152,452)),('string',(1000,505)),('cornice',(1727,195)),('top',(1400,95)),('door l',(1115,970)),('door r',(1300,970)),('win crown',(1190,270)),('sill',(1190,462)),('win arch outer',(1190,220))]: print(900,n,on(900,u,0,-12.81))
