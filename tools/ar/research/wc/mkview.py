# Page that draws the model with the app's own shaders from given camera poses, optionally over a photo
import json,base64,sys
from pathlib import Path
R=Path('C:/Users/ahmad/StudioProjects/tourathi'); S=R/'android/app/src/main/assets/shaders'; q=lambda n:json.dumps((S/n).read_text(encoding='utf8').strip())
V=json.load(open('views.json')); b=base64.b64encode((R/'assets/ar/mafraq-umm-al-jimal-west-church/model.glb').read_bytes()).decode()
html=f"""<!doctype html><meta charset=utf8><title>check</title><body style="margin:0;background:#9db7d0"><script>{(R/'tools/ar/app_renderer.js').read_text(encoding='utf8')}
const V={json.dumps(V)}, B=Uint8Array.from(atob("{b}"),c=>c.charCodeAt(0)); window.done=0;
async function go(){{ for(const v of V){{ const d=document.createElement('div'); d.style.cssText=`position:relative;width:${{v.w}}px;height:${{v.h}}px;display:inline-block;background:linear-gradient(#7fa8cf,#cfdbe2)`; document.body.append(d);
 if(v.photo){{const i=new Image(); i.src=v.photo; i.style.cssText='position:absolute;width:100%;height:100%'; await i.decode(); d.append(i);}}
 const c=document.createElement('canvas'); c.width=v.w;c.height=v.h;c.style.cssText='position:absolute;inset:0'; d.append(c); const gl=c.getContext('webgl2',{{alpha:true,premultipliedAlpha:true,antialias:true,preserveDrawingBuffer:true}});
 const r=appRenderer(gl,{{vert:{q('monument.vert')},frag:{q('monument.frag')},shadowVert:{q('shadow.vert')},shadowFrag:{q('shadow.frag')}}},B);
 const N=.3,F=300,[f,cx,cy]=v.k; const P=new Float32Array([2*f/v.w,0,0,0,0,2*f/v.h,0,0,1-2*cx/v.w,2*cy/v.h-1,-(F+N)/(F-N),-1,0,0,-2*F*N/(F-N),0]);
 r({{view:new Float32Array(v.view),projection:P,width:v.w,height:v.h,sun:v.sun,opacity:v.opacity??1,min:v.min??.2}}); window.done++; }} }}
go().catch(e=>document.title='ERR '+e.message)</script>"""
open('www/index.html','w',encoding='utf8').write(html); print(len(html))
