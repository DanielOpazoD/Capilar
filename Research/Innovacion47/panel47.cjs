const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{resolve}=require('node:path');
(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 try{
 const p=await b.newPage({viewport:{width:1180,height:1040}});
 const err=[];p.on('pageerror',x=>err.push(x.toString()));
 await p.goto(pathToFileURL(resolve(process.env.Y,'Explorar.html')).href);
 const ready=async()=>p.waitForFunction(()=>{const v=document.querySelector('video');return v.readyState>1&&!v.seeking&&Math.abs(v.currentTime-seq[idx].t)<.02},null,{timeout:15000});
 const score=()=>p.evaluate(()=>['color','advance','chance','band','issued'].map(k=>$(k).textContent));
 for(let i=0;i<7;i++){
  await p.selectOption('#which',''+i);await ready();
  if(i===0){
   assert.equal(await p.locator('#map circle').count(),86);
   await p.uncheck('#sites');assert.equal(await p.locator('#map circle').count(),0);await p.check('#sites');
   await p.click('#rewind');await p.waitForFunction(()=>!preview);await ready();
  }
  for(const h of [4,2,1]){
   await p.click('[data-h="'+h+'"]');
   const before=await score();
   assert.equal(await p.textContent('#actual'),'');
   await p.click('#go');await ready();
   assert.deepEqual(before,await score());
   assert.match(await p.textContent('#actual'),/^Observado/);
   if(i===0&&h===4)await p.screenshot({path:process.env.U+'/corto.png',fullPage:true});
   await p.click('#go');await p.selectOption('#which',''+i);
  }
  await p.click('#end');await ready();
  const value=await p.textContent('#new');console.log(i,value,await p.textContent('#frame'));
  if(i===0)assert.match(value,/3,47/);
  if(i===2||i===3)assert.match(value,/Sin confirmación/);
  if(i===5)assert.match(value,/falso positivo/);
  assert.ok(await p.isDisabled('#go'));
  assert.equal(await p.textContent('#chance'),'—');
  assert.ok(await p.evaluate(()=>seq[idx].t-sample.start<=10));
 }
 await p.selectOption('#which','0');await p.click('#next');await p.click('#prev');
 await p.click('#play');await p.waitForFunction(()=>idx>0);await p.click('#play');
 await p.setViewportSize({width:375,height:812});await p.click('summary');await ready();
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await p.screenshot({path:process.env.U+'/movil2.png',fullPage:true});
 assert.deepEqual(err,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
