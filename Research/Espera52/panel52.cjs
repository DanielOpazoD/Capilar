const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 try{
 const p=await browser.newPage({viewport:{width:1050,height:950}});
 const errors=[];p.on('pageerror',e=>errors.push(e.toString()));
 await p.context().setOffline(true);
 const out=process.env.E||resolve('../../../outputs/Capilar-52');
 await p.goto(pathToFileURL(resolve(out,'Explorar.html')).href);
 const ready=()=>p.waitForFunction(()=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-item().onset-cursor())<.01&&$('stamp').textContent.length>0,null,{timeout:10000});
 await ready();const n=await p.locator('option').count();assert.ok(n>=5);
 let delayed=0;
 for(let j=0;j<n;j++){
  await p.selectOption('#which',String(j));await ready();
  if(!j){
   await p.screenshot({path:resolve(out,'Vista.png'),fullPage:true});
   for(const [key,chart] of [['truth','plot'],['spot','image']]){
    const snap=()=>p.evaluate(s=>$(s).toDataURL().length,chart);
    const a=await snap();await p.click('#'+key);assert.notEqual(a,await snap());await p.click('#'+key);
   }
  }
  if(await p.locator('#last').isEnabled()){
   delayed++;
   await p.click('#first');await ready();assert.equal(await p.textContent('#current'),'Pendiente');
   assert.ok(await p.evaluate(()=>cursor()<=item().states[0].at+.001));
   await p.click('#last');await ready();assert.notEqual(await p.textContent('#current'),'Pendiente');
  }
  await p.locator('#seek').fill('1.5');await ready();await p.click('#end');await ready()
 }
 assert.ok(delayed>=1);
 await p.selectOption('#which','0');await ready();await p.click('#play');
 await p.waitForFunction(()=>playing&&cursor()>.8&&cursor()<2.5);await p.click('#play');await ready();
 await p.click('#end');await ready();await p.click('summary');assert.equal(await p.locator('#models .clock').count(),4);
 for(const width of [320,375,390,630,655,720,805,830,1300]){
  await p.setViewportSize({width,height:915});
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'ancho '+width);
  if(width===390){await p.evaluate(()=>window.scrollTo(0,0));await p.screenshot({path:resolve(out,'Movil.png'),fullPage:true})}
 }
 assert.deepEqual(errors,[]);console.log(n,'escenas,',delayed,'esperas, marcas, reproducción y 10 anchos sin conexión.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
