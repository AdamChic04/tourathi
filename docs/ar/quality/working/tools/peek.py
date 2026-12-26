import pickle,sys,numpy as np,json
def d(x,n=0,k=''):
    p='  '*n+str(k)+': '
    if isinstance(x,np.ndarray): print(p,'arr',x.shape,x.dtype)
    elif isinstance(x,dict):
        print(p,'dict',len(x)); [d(v,n+1,kk) for kk,v in list(x.items())[:4]]
    elif isinstance(x,(list,tuple)):
        print(p,type(x).__name__,len(x)); [d(v,n+1,i) for i,v in enumerate(x[:4])] if n<4 else None
    else: print(p,type(x).__name__,str(x)[:90])
for f in sys.argv[1:]:
    print('##',f)
    try:
        if f.endswith('.npz'): z=np.load(f,allow_pickle=True); d({k:z[k] for k in z})
        elif f.endswith('.json'): d(json.load(open(f,encoding='utf8')))
        else: d(pickle.load(open(f,'rb')))
    except Exception as e: print(e)
