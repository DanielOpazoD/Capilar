const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 try {
  const p=await b.newPage({viewport:{width:1000,height:780}});
  const out=process.env.E||resolve('../../../outputs/Capilar-52');const errors=[];p.on('pageerror',e=>errors.push(e.toString()));await p.context().setOffline(true);
  await p.goto(pathToFileURL(resolve(out,'Pares.html')).href);
  const ready=()=>p.waitForFunction(()=>videos.every((v,j)=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-s().clips[j].start-tick()/s().fps)<.01),null,{timeout:10000});
  for (let j=0;j<2;j++){
   await p.selectOption('#which',String(j));await ready();
   assert.equal(await p.textContent('#status'),'Mismos píxeles');
   if(!j)await p.screenshot({path:resolve(out,'Pares.png'),fullPage:true});
   await p.click('#diff');await ready();assert.equal(await p.textContent('#status'),'Los píxeles ya difieren');
   await p.click('#end');await ready();assert.equal(await p.textContent('#ca'),j?'89,0 %':'88,0 %');
   assert.ok(await p.evaluate(()=>s().clips[1].truth[tick()]>90));await p.click('#answer');await ready();
  }
  for(const width of [320,390,760,820,1280]){
   await p.setViewportSize({width,height:860});
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  assert.deepEqual(errors,[]);console.log('Dos pares, cuatro videos, cambio de fecha y cinco anchos verificados.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
