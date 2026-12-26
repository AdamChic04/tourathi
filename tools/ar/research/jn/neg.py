from fz import *
import glob
if __name__=='__main__':
    t=time.time(); refs=pickle.load(open('refs.pkl','rb'))
    N=[f'tp/{i:02d}.jpg' for i in [4]+list(range(9,33)) if os.path.exists(f'tp/{i:02d}.jpg')]+sorted(glob.glob('../ar/gt/*.jpg'))
    r=test(refs,[(f,960,[.7,1.0,1.5]) for f in N]); hit=[(f,x['n'],x['cam'].round(1).tolist()) for f,x in zip(N,r) if x]
    print('negatives',len(N),'false matches',len(hit),hit,round(time.time()-t),'s')
