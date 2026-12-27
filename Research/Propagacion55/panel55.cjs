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
 const out=process.env.Q||resolve('../../../outputs/Capilar-55');
 await p.goto(pathToFileURL(resolve(out,'Explorar.html')).href,{timeout:90000});
 const ready=()=>p.waitForFunction(()=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-item().onset-cursor())<.01&&$('stamp').textContent.length>0,null,{timeout:20000});
 await ready();const n=await p.locator('option').count();assert.ok(n>=5);
 let delayed=0,opps=0;
 for(let j=0;j<n;j++){
  await p.selectOption('#which',String(j));await ready();
  if(!j){
   await p.screenshot({path:resolve(out,'Vista.png'),fullPage:true});
   for(const [key,chart] of [['truth','plot'],['spot','image'],['cell','image']]){
    const snap=()=>p.evaluate(s=>$(s).toDataURL().length,chart);
    const a=await snap();await p.click('#'+key);assert.notEqual(a,await snap());await p.click('#'+key);
   }
  }
  assert.equal(await p.locator('.ratebox .map button').count(),50);
  await p.locator('#rateSeek').fill('1.2');await ready();
  if(!j){
   await p.locator('#chroma button').nth(3).click();
   for(const wanted of [1,0]){
    await p.click('#partner');await ready();
    assert.ok(await p.evaluate(w=>scene===w&&zone===3&&Math.abs(cursor()-1.2)<.002,wanted))
   }
  }
  await p.locator('#redmap button').nth(8).click();
  assert.equal(await p.locator('#chroma button').nth(8).getAttribute('aria-pressed'),'true');
  assert.ok(await p.evaluate(()=>state().field.length>0 && Math.abs(cursor()-1.2)<.01));
  await p.click('#end');await ready();
  const current=await p.textContent('#current');
  await p.locator('details summary').first().click();await p.click('#fixed');assert.equal(await p.inputValue('#ratio'),'45');
  assert.match(await p.textContent('#hyp'),/Ensayo manual/);
  await p.locator('#ratio').fill('100');assert.equal(await p.textContent('#current'),current);
  await p.click('#reset');assert.ok(await p.evaluate(()=>Math.abs(+$('ratio').value-state().space*100)<.01));
  await p.locator('details summary').first().click();
  if(await p.locator('#extra').isVisible()){
    assert.equal(await p.locator('#extra .map button').count(),50);
    await p.locator('#delays button').nth(11).click();
    assert.equal(await p.locator('#light button').nth(11).getAttribute('aria-pressed'),'true');
  }
  const count=await p.locator('#visits button').count();assert.ok(count>=1);
  if(count>1)delayed++;
  for(let k=0;k<count;k++){
   await p.locator('#visits button').nth(k).click();await ready();opps++;
   assert.equal(await p.locator('#visits button[aria-pressed="true"]').count(),1);
   assert.equal(await p.locator('#models .clock').count(),10);
   assert.equal(await p.locator('#models .best').count(),1);
   if(k+1<count)assert.equal(await p.textContent('#current'),'Pendiente');
   else assert.notEqual(await p.textContent('#current'),'Pendiente');
   assert.ok(await p.evaluate(()=>Math.abs(cursor()-state().at)<.002&&Math.abs(state().weights.reduce((x,y)=>x+y)-1)<.00001));
  }
  await p.locator('#seek').fill('1.5');await ready();await p.click('#end');await ready()
 }
 assert.ok(delayed>=1);
 await p.selectOption('#which','0');await ready();await p.click('#play');
 await p.waitForFunction(()=>playing&&cursor()>.7&&cursor()<3.5);await p.click('#play');await ready();
 await p.click('#end');await ready();
 for(const width of [320,375,390,530,630,655,720,805,830,1300]){
  await p.setViewportSize({width,height:915});
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'ancho '+width);
  if(width===390){await p.evaluate(()=>window.scrollTo(0,0));await p.screenshot({path:resolve(out,'Movil.png'),fullPage:true})}
 }
 await p.locator('#shadeTime').fill('3.5');
 await p.waitForFunction(()=>Array.from(document.querySelectorAll('#shadePair video')).every((v,i)=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-lightTest.pair[i].t0-3.5)<.01));
 assert.equal(await p.locator('#shadePair video').count(),2);
 await p.setViewportSize({width:1080,height:850});
 await p.locator('#challenge').screenshot({path:resolve(out,'Reflejos.png')});
 assert.deepEqual(errors,[]);console.log(n,'escenas,',opps,'decisiones,',delayed,'esperas, reproducción y 11 anchos sin conexión.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
