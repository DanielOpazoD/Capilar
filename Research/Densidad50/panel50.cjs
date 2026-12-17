const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {resolve} = require('node:path');
(async()=>{
const browser = await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
try {
 const p=await browser.newPage({viewport:{width:1140,height:925},colorScheme:'light'});
 const errors=[];
 p.on('pageerror',e=>errors.push(e.toString()));
 await p.context().setOffline(true);
 await p.goto(pathToFileURL(resolve(process.env.O,'Explorar.html')).href);
 const ready=()=>p.waitForFunction(()=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-sample().start-sample().offset[+$('time').value][0])<.01&&$('explain').textContent.length>0,null,{timeout:6000});
 const fits=async()=>assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await ready();await fits();
 await p.screenshot({path:resolve(process.env.O,'Vista.png'),fullPage:true});
 for(let i=0;i<8;i++){
  await p.selectOption('#case',String(i));await ready();await fits();
  for(let j=0;j<5;j++){
   await p.locator('#sizes button').nth(j).click();
   assert.ok(await p.evaluate(()=>document.querySelector('#explain').textContent.startsWith(counts[density])));
  }
 }
 for(const n of ['todos','sin_reflejo','reflejo','108','144','216']){
  await p.selectOption('#cohort',n);
  for(let k=0;k<3;k++){
   await p.locator('#cadence button').nth(k).click();
   assert.ok(await p.evaluate(()=>[...document.querySelectorAll('.line strong')].every((b,i)=>b.textContent===fmt(stats[$('cohort').value].mae[5*rate+i],3)+' s')));
  }
 }
 await p.selectOption('#case','0');await ready();
 await p.click('#play');await p.waitForFunction(()=>Number($('time').value)>sample().offset.length*.28);
 await p.click('#play');await ready();
 const grab=()=>p.evaluate(()=>$('zoom').toDataURL().length);
 const before=await grab();await p.uncheck('#show');assert.notEqual(await grab(),before);
 await p.check('#show');
 for(const width of [320,390,730,750,820,925,1380]){
   await p.setViewportSize({width,height:880});await fits();
   if(width===390)await p.screenshot({path:resolve(process.env.Z,'movil.png'),fullPage:true});
 }
 await p.emulateMedia({colorScheme:'dark'});await fits();
 assert.deepEqual(errors,[]);console.log('8 tomas, 40 selecciones de malla, 90 cifras verificadas, reproducción, visibilidad, 8 anchos, sin red.');
} finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
