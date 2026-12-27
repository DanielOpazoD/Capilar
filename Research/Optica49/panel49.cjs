const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {resolve} = require('node:path');
(async()=>{
const browser = await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
try{
 const p = await browser.newPage({viewport:{width:1150,height:910},colorScheme:'light'});
 const errors = [];
 p.on('pageerror',e=>errors.push(e.toString()));
 await p.context().setOffline(true);
 await p.goto(pathToFileURL(resolve(process.env.Y,'Explorar.html')).href);
 const ready = ()=>p.waitForFunction(()=>[0,1].every(i=>{
   let video=$('video'+i);
   return video.readyState>=2&&!video.seeking&&Math.abs(video.currentTime-cases[current].clips[i].start-Number($('time').value))<.022;
 }),null,{timeout:9000});
 const fits = async()=>assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 for(let i=0;i<8;i++){
  await p.selectOption('#which',String(i));await ready();await fits();
  assert.equal(await p.locator('#results tr').count(),2);
  if(i===0){
   await p.screenshot({path:resolve(process.env.Y,'Vista.png'),fullPage:true});
   assert.equal(await p.locator('figure circle').count(),50);
   await p.uncheck('#points');assert.equal(await p.locator('figure circle').count(),0);
   await p.check('#points');await p.click('#truth');assert.equal(await p.locator('#plot polyline').count(),2);
   await p.click('#color');assert.equal(await p.locator('#plot polyline').count(),3);
  }
  if(i===7){
   assert.equal(await p.evaluate(()=>item().clips[0].src===item().clips[1].src),true);
   assert.equal(await p.locator('#color').isVisible(),false);
  }
  await p.click('#end');await ready();
  assert.equal(await p.inputValue('#time'),'10');
 }
 await p.selectOption('#which','0');await p.click('#play');
 await p.waitForFunction(()=>Number($('time').value)>1.48);
 await p.click('#play');await ready();
 await p.locator('summary').click();
 assert.equal(await p.locator('#overall tr').count(),5);
 for(const width of [320,390,720,760,860,980,1380]){
   await p.setViewportSize({width,height:890});
   for(let i=0;i<8;i++){
     await p.selectOption('#which',String(i));await ready();await fits();
   }
   if(width===390){
     await p.selectOption('#which','0');await ready();
     await p.screenshot({path:resolve(process.env.U,'movil.png'),fullPage:true});
   }
 }
 await p.emulateMedia({colorScheme:'dark'});await fits();assert.deepEqual(errors,[]);
 console.log('Ocho parejas, 64 aperturas, dos modos de curva, reproducción, marcas, navegación y anchos de 320 a 1380 px sin red.');
} finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
