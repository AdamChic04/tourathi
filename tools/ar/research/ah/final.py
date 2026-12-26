from var import *; import var,glob
if __name__=='__main__':
    t=time.time(); start(); V=pickle.load(open('votes.pkl','rb')); refs=group(V,[-150,-60,-28,0,35,75,130,210],5000,2); pickle.dump(refs,open('refs.pkl','wb')); print('groups',[len(x) for x,_ in refs])
    for side in (960,640):
        r=test(refs,[(f'ph/{i:03d}.jpg',side,GS) for i in UN],6); print(side,'unseen found',sum(x is not None for x in r),'of',len(UN),[(i,x['n'],x['cam'].round(1).tolist()) for i,x in zip(UN,r) if x],round(time.time()-t),'s',flush=True)
    neg=sorted(glob.glob('../ar/gt/*.jpg'))+sorted(glob.glob('../jn/ph/*.jpg'))[:60]; r=test(refs,[(f,960,GS[::2]) for f in neg],6); print('false matches',sum(x is not None for x in r),'of',len(neg),round(time.time()-t),'s')
