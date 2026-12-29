// Test the real interaction and collision code without a GPU. Rendering is tested separately.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync('assets/immersive/experience.js','utf8');
function simulate(site,file){
 let now=1000,raf=null;const handlers={};
 const noop=()=>{},gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getParameter:()=>2048,checkFramebufferStatus:()=>1,FRAMEBUFFER_COMPLETE:1,getError:()=>0},{get(o,k){return k in o?o[k]:/^\p{Lu}[A-Z0-9_]+$/u.test(k)?1:()=>({});}});
 const stub={style:{},textContent:'',classList:{add:noop,remove:noop},addEventListener:noop};
 const canvas={...stub,clientWidth:900,clientHeight:680,width:900,height:680,getContext:()=>gl,getBoundingClientRect:()=>({left:0,top:0,width:900,height:680}),setPointerCapture:noop,addEventListener:(n,f)=>{(handlers[n]??=[]).push(f);}};
 const context={console,URLSearchParams,location:{search:'?site='+site},document:{getElementById:id=>id==='world'?canvas:{...stub},documentElement:{},addEventListener:noop},window:{addEventListener:noop},requestAnimationFrame:f=>{raf=f;return 1;},cancelAnimationFrame:noop,devicePixelRatio:1,TextDecoder,atob,Uint8Array,Float32Array,Uint32Array,DataView,ArrayBuffer,performance:{now:()=>now},clearTimeout:noop,setTimeout:()=>1};
 vm.createContext(context);vm.runInContext(source,context);
 const app=context.window.TourathiSimulation,buf=fs.readFileSync(file);app.load(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength));assert(app.state().ready);
 function frame(dt=100){now+=dt;raf(now);}
 function ptr(event,x,y,id=1){for(let h of handlers[event]||[])h({pointerId:id,clientX:x,clientY:y,type:event,preventDefault:noop});}
 frame();let start=app.state();assert(start.contextTriangles>20000,'landscape missing');ptr('pointerdown',450,340);for(let i=0;i<400;i++)frame();ptr('pointerup',450,340);frame();let walked=app.state();
 assert(Math.hypot(walked.foot[0]-start.foot[0],walked.foot[2]-start.foot[2])>2,'walking failed');
 ptr('pointerdown',450,340);ptr('pointermove',550,375);ptr('pointerup',550,375);frame();let turned=app.state();assert(Math.abs(turned.yaw-start.yaw)>.2);
 ptr('pointerdown',300,200,1);ptr('pointerdown',500,200,2);ptr('pointermove',570,200,2);ptr('pointerup',570,200,2);ptr('pointerup',300,200,1);frame();assert(app.state().fov<turned.fov,'pinch failed');
 console.log(site,JSON.stringify({start:start.foot,afterWalk:walked.foot,collisions:walked.collisions,doorVertices:walked.doorVertices,turnedYaw:turned.yaw,pinchFov:app.state().fov}));
 if(site.includes('temple')) assert(walked.foot[2]<-13,'did not enter modeled temple cella');
}
simulate('jerash-nymphaeum','assets/ar/jerash-nymphaeum/model.glb');simulate('jerash-temple-of-artemis','assets/ar/jerash-temple-of-artemis/model.glb');
simulate('jerash-temple-of-zeus','assets/ar/jerash-temple-of-zeus/model.glb');
