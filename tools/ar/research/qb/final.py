from var import *; import var,glob
if __name__=='__main__':
    t=time.time(); start('lift2.pkl'); L=var.L
    with Pool(6,start,('lift2.pkl',)) as Q: V={k:(v,X) for k,v,X in Q.map(votes,[(k,) for k in L],chunksize=3)}
    refs=group(V,[-180,-110,-80,-62,-45,-25,3,13,180],5000,2); pickle.dump(refs,open('refs.pkl','wb')); print('groups',[len(x) for x,_ in refs],round(time.time()-t))
    A=np.concatenate([x for x,_ in refs]); print(A.min(0),A.max(0))
    ex=[73,75,22,8,26]; r=test(refs,[(f'ph/{i:03d}.jpg',960,GS) for i in ex],5); print('spare',[(i,x and (x['n'],x['cam'].round(0).tolist())) for i,x in zip(ex,r)])
    import random; random.seed(2); neg=sorted(glob.glob('../ar/gt/*.jpg')); neg=neg[:60]+sorted(glob.glob('../jn/ph/*.jpg'))[:40]+sorted(glob.glob('../ah/ph/*.jpg'))[:40]; print('others',len(neg)); r=test(refs,[(f,960,GS[::2]) for f in neg],6); print('false matches',[(f,x['n']) for f,x in zip(neg,r) if x],'of',len(neg),round(time.time()-t),'s')
