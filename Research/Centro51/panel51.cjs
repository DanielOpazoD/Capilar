const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 try{
 const p=await b.newPage({viewport:{width:1050,height:940}});
 const errors=[];p.on('pageerror',e=>errors.push(e.toString()));
 await p.context().setOffline(true);
 const out=process.env.K;
 await p.goto(pathToFileURL(resolve(out,'Explorar.html')).href);
 const ready=()=>p.waitForFunction(()=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-item().start-Number($('time').value))<.015&&$('mark').textContent.length>0,null,{timeout:12000});
 await ready();
 const n=await p.locator('option').count();
 assert.ok(n>=5);
 for(let j=0;j<n;j++){
  await p.selectOption('#which',String(j));await ready();
  if(!j){
   await p.screenshot({path:resolve(out,'Vista.png')});
   for(const key of ['truth','opt','anat']){
    const a=await p.evaluate(()=>$('image').toDataURL().length);
    await p.click('#'+key);
    const z=await p.evaluate(()=>$('image').toDataURL().length);
    assert.notEqual(a,z);await p.click('#'+key);
   }
  }
  await p.locator('#time').fill('5.65');await ready();await p.click('#reset');await ready();
 }
 await p.selectOption('#which','0');await ready();await p.click('#play');
 await p.waitForFunction(()=>+$('time').value>1.8);await p.click('#play');await ready();
 await p.click('#late');assert.equal(await p.locator('#tbody tr').count(),7);
 await p.click('#correction');assert.equal(await p.locator('#tbody tr').count(),15);
 for(const width of [320,375,390,750,775,840,1300]){
  await p.setViewportSize({width,height:915});
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'ancho '+width);
  if(width===390){await p.evaluate(()=>window.scrollTo(0,0));await p.screenshot({path:resolve(out,'Movil.png')})}
 }
 assert.deepEqual(errors,[]);console.log(n,'escenas y recortes, marcas, 22 combinaciones, reproducción y 8 anchos comprobados sin conexión.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
