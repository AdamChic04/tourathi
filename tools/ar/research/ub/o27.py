from ortho7 import *
A=ortho(146,2,-24.1,-10,8,2,13,'x1.jpg',50); B=ortho(37,2,-24.1,-10,8,2,13,'x2.jpg',50); cv2.imwrite('oD7.jpg',np.vstack([A,B]))
A=ortho(189,2,0,-28.5,-20,1,16,'x3.jpg',60); B=ortho(37,2,0,-28.5,-20,1,16,'x4.jpg',60); C=ortho(59,0,-27.75,-34,1,0,16,'x5.jpg',30); D=ortho(140,0,-27.75,-34,1,0,16,'x6.jpg',30)
C=np.vstack([C,D]); C=C[:900]; C=cv2.copyMakeBorder(C,0,900-C.shape[0],0,0,0); cv2.imwrite('oE7.jpg',np.hstack([A,B,C]))
Y=np.array(list(M.Y.values())); w=(Y[:,0]>-6)&(Y[:,0]<8)&(Y[:,1]>3)&(Y[:,1]<14)&(Y[:,2]>-36)&(Y[:,2]<-20); print(w.sum(),np.percentile(Y[w],[2,10,25,50,75,90,98],0).round(1))
