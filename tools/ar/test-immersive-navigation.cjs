// Test the real interaction and collision code without a GPU. Rendering is tested separately.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync('assets/immersive/experience.js','utf8');
function simulate(site,file){
 let now=1000,raf=null;const handlers={};
 const noop=()=>{},gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getParameter:()=>2048,checkFramebufferStatus:()=>1,FRAMEBUFFER_COMPLETE:1,getError:()=>0},{get(o,k){return k in o?o[k]:/^\p{Lu}[A-Z0-9_]+$/u.test(k)?1:()=>({});}});
 const stub={style:{},textContent:'',classList:{add:noop,remove:noop,toggle:noop},addEventListener:noop};
 const canvas={...stub,clientWidth:900,clientHeight:680,width:900,height:680,getContext:()=>gl,getBoundingClientRect:()=>({left:0,top:0,width:900,height:680}),setPointerCapture:noop,addEventListener:(n,f)=>{(handlers[n]??=[]).push(f);}};
 const context={console,URLSearchParams,location:{search:'?site='+site},document:{getElementById:id=>id==='world'?canvas:{...stub},documentElement:{},addEventListener:noop},window:{addEventListener:noop},requestAnimationFrame:f=>{raf=f;return 1;},cancelAnimationFrame:noop,devicePixelRatio:1,TextDecoder,atob,Uint8Array,Float32Array,Uint32Array,DataView,ArrayBuffer,performance:{now:()=>now},clearTimeout:noop,setTimeout:()=>1};
 vm.createContext(context);vm.runInContext(source,context);
 const app=context.window.TourathiSimulation,buf=fs.readFileSync(file);app.load(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength));assert(app.state().ready);
 function frame(dt=100){now+=dt;raf(now);}
 function ptr(event,x,y,id=1){for(let h of handlers[event]||[])h({pointerId:id,clientX:x,clientY:y,type:event,preventDefault:noop});}
 frame();let start=app.state();assert.equal(start.mode,'present');assert(start.presentTriangles>0&&start.presentTriangles<start.triangles);
 ptr('pointerdown',450,340);for(let i=0;i<40;i++)frame();ptr('pointerup',450,340);frame();let still=app.state();assert.deepEqual(still.camera,start.camera,'holding must not walk');
 ptr('pointerdown',450,340);ptr('pointermove',1350,375);ptr('pointerup',1350,375);frame();let turned=app.state();assert(Math.abs(turned.yaw-start.yaw)>6,'360 orbit failed');
 ptr('pointerdown',300,200,1);ptr('pointerdown',500,200,2);ptr('pointermove',570,200,2);ptr('pointerup',570,200,2);ptr('pointerup',300,200,1);frame();assert(app.state().radius<turned.radius,'pinch failed');
 app.timeTravel();for(let i=0;i<40;i++)frame();assert.equal(app.state().mode,'scan');assert(app.state().scanProgress>.3&&app.state().scanProgress<.7);
 for(let i=0;i<50;i++)frame();assert.equal(app.state().mode,'past');assert.equal(app.state().scanProgress,1);
 app.timeTravel();frame();assert.equal(app.state().mode,'present');assert.deepEqual(app.state().foot,start.foot);
 console.log(site,JSON.stringify({triangles:start.triangles,ruins:start.presentTriangles,rotation:turned.yaw,radius:app.state().radius,mode:app.state().mode}));
}
simulate('jerash-nymphaeum','assets/ar/jerash-nymphaeum/model.glb');simulate('jerash-temple-of-artemis','assets/ar/jerash-temple-of-artemis/model.glb');
simulate('jerash-temple-of-zeus','assets/ar/jerash-temple-of-zeus/model.glb');
