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
  assert.equal(before.mode,'present');assert(before.presentTriangles<before.triangles);
  await page.locator('#site-photo').click();assert(await page.locator('#field-image').evaluate(img=>img.src.startsWith('data:image/jpeg')));
  await page.locator('#photo-close').click();
  await page.mouse.move(550,370);await page.mouse.down();await page.waitForTimeout(1000);await page.mouse.up();
  const still=await page.evaluate(()=>TourathiSimulation.state());assert.deepEqual(still.camera,before.camera);
  await page.locator('#time-toggle').click();
  await page.waitForFunction(()=>TourathiSimulation.state().mode==='scan'&&TourathiSimulation.state().scanProgress>.25,null,{timeout:20000});
  await page.screenshot({path:'immersive-screenshots/'+site+'-scan.png'});
  await page.waitForFunction(()=>TourathiSimulation.state().mode==='past',null,{timeout:30000});
  await page.screenshot({path:'immersive-screenshots/'+site+'-past.png'});
  await page.mouse.move(550,370);await page.mouse.down();await page.mouse.move(680,415,{steps:6});await page.mouse.up();
  await page.mouse.wheel(0,-220);await page.waitForTimeout(700);const after=await page.evaluate(()=>TourathiSimulation.state());
  assert(Math.abs(after.yaw-before.yaw)>.2);assert(after.radius<before.radius);assert.deepEqual(after.foot,before.foot);assert.equal(after.glError,0);assert.equal(errors.length,0,errors.join('\n'));
  await page.locator('#time-toggle').click();await page.waitForFunction(()=>TourathiSimulation.state().mode==='present');
  console.log(site,JSON.stringify({triangles:after.triangles,presentTriangles:before.presentTriangles,rotation:after.yaw,radius:after.radius,shadow:after.shadow}));
  await page.close();
 }
 } finally {if(browser)await browser.close();server.kill();fs.rmSync(dir,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exit(1);});
