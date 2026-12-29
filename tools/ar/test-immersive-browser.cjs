const {chromium}=require('playwright');
const {spawn}=require('node:child_process');
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path'),os=require('node:os');
(async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'tourathi-visit-'));
 fs.writeFileSync(path.join(dir,'index.html'),fs.readFileSync('assets/immersive/experience.html','utf8').replace('/*SIMULATION_SCRIPT*/',fs.readFileSync('assets/immersive/experience.js','utf8')));
 const sites=['jerash-nymphaeum','jerash-temple-of-artemis','jerash-temple-of-zeus'];
 for(const site of sites) fs.copyFileSync('assets/ar/'+site+'/model.glb',path.join(dir,site+'.glb'));
 const server=spawn('python3',['-m','http.server','8765','--bind','127.0.0.1','--directory',dir],{stdio:'ignore'});
 let browser;
 try{
 await new Promise(r=>setTimeout(r,600));
 browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 fs.mkdirSync('immersive-screenshots',{recursive:true});
 for(const site of sites){
  const page=await browser.newPage({viewport:{width:1100,height:740},deviceScaleFactor:1});
  const errors=[];page.on('pageerror',err=>errors.push(err.message));page.on('console',m=>{if(m.type()==='error'&&!m.text().includes('favicon'))errors.push(m.text())});
  await page.goto('http://127.0.0.1:8765/index.html?site='+site+'&model='+site+'.glb');
  await page.waitForFunction(()=>window.TourathiSimulation?.state().ready&&window.TourathiSimulation.state().triangles>0,null,{timeout:60000});
  await page.waitForTimeout(1200);
  const before=await page.evaluate(()=>TourathiSimulation.state());
  await page.screenshot({path:'immersive-screenshots/'+site+'.png'});
  await page.mouse.move(550,370);await page.mouse.down();await page.waitForTimeout(2800);await page.mouse.up();
  await page.waitForTimeout(600);const walk=await page.evaluate(()=>TourathiSimulation.state());
  assert(Math.hypot(walk.foot[0]-before.foot[0],walk.foot[2]-before.foot[2])>.15,'No walk');
  await page.mouse.move(550,370);await page.mouse.down();await page.mouse.move(680,415,{steps:6});await page.mouse.up();
  await page.mouse.wheel(0,-220);await page.waitForTimeout(700);const after=await page.evaluate(()=>TourathiSimulation.state());
  assert(Math.abs(after.yaw-walk.yaw)>.2);assert(after.fov<walk.fov);assert.equal(after.glError,0);assert(after.contextTriangles>20000,'landscape missing');assert.equal(after.shadow,true,'shadow framebuffer failed');assert.equal(errors.length,0,errors.join('\n'));
  console.log(site,JSON.stringify({triangles:after.triangles,moved:walk.foot,rotation:after.yaw,fov:after.fov,shadow:after.shadow,doorVertices:after.doorVertices}));
  await page.close();
 }
 } finally {if(browser)await browser.close();server.kill();fs.rmSync(dir,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exit(1);});
