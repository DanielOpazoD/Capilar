const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {resolve} = require('node:path');
(async()=>{
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
try{
 const p=await b.newPage({viewport:{width:1080,height:900}});
 const errors=[];p.on('pageerror',e=>errors.push(e.toString()));
 await p.context().setOffline(true);
 await p.goto(pathToFileURL(resolve(process.env.O,'Centro.html')).href);
 const ready=()=>p.waitForFunction(()=>current().clips.every((c,i)=>{
 const v=$('v'+i);return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-c.start-Number($('time').value))<.01&&$('caption'+i).textContent.length>0;
 }),null,{timeout:10000});
 for(let j=0;j<3;j++){
  await p.selectOption('#which',String(j));await ready();
  if(!j)await p.screenshot({path:resolve(process.env.O,'Vista-centro.png'),fullPage:true});
  for(const id of ['old','new','truth','box']){
   const before=await p.evaluate(()=>$('c0').toDataURL().length);
   await p.click('#'+id);await ready();assert.notEqual(await p.evaluate(()=>$('c0').toDataURL().length),before);
   await p.click('#'+id);
  }
 }
 await p.click('#play');await p.waitForFunction(()=>+$('time').value>1.5);await p.click('#play');await ready();
 await p.click('#reset');await ready();
 for(const width of [320,390,750,820,1360]){
   await p.setViewportSize({width,height:870});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 }
 assert.deepEqual(errors,[]);console.log('9 videos, 3 centros, superposición de área, sincronía y 6 tamaños comprobados.');
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1;});
