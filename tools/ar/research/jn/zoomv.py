from over import *
def crop(k,x0,y0,w,out_w,**kw):
    full=photo(k,out_w*2,**kw); v=dict(full); h=int(min(620,full['h']-y0)); im=cv2.imread(f'www/u{k}.jpg')[y0:y0+h,x0:x0+w]; n=f'c{k}_{x0}_{y0}.jpg'; cv2.imwrite('www/'+n,im); f,cx,cy=full['k']; v.update(w=im.shape[1],h=im.shape[0],k=[f,cx-x0,cy-y0],photo=n); return v
json.dump([crop(17,420,60,760,770,opacity=.5,min=.5),crop(17,420,460,760,770,opacity=.5,min=.5)],open('views.json','w'))
