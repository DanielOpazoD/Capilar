const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 try{
 const p=await browser.newPage({viewport:{width:1150,height:990}});
 const out=process.env.Q||resolve('../../../outputs/Capilar-57');
 const errors=[];p.on('pageerror',e=>errors.push(e.toString()));
 await p.context().setOffline(true);
 await p.goto(pathToFileURL(resolve(out,'Explorar.html')).href,{timeout:90000});
 const ready=()=>p.waitForFunction(()=>movies.every((v,i)=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-pair[i].start-cursor())<.01),null,{timeout:20000});
 await ready();
 const n=await p.locator('#case option').count();assert.equal(n,5);
 const modes=p.locator('#modes button');
 for(let j=0;j<n;j++){
  await p.selectOption('#case',String(j));await ready();
  if(!j){
   await p.screenshot({path:resolve(out,'Vista.png'),fullPage:true});
   for(const [el,c] of [['truth','plot'],['spots','camB']]){
    const snap=()=>p.evaluate(id=>$(id).toDataURL().length,c);
    const z=await snap();await p.click('#'+el);assert.notEqual(z,await snap());await p.click('#'+el)
   }
   await p.click('#play');await p.waitForFunction(()=>cursor()>pair[1].peak+.1);await p.click('#play');await ready();
  }
  await p.selectOption('#region','13');assert.equal(await p.isDisabled('#band'),true);
  await p.selectOption('#region','0');assert.equal(await p.isEnabled('#band'),true);
  const shade=await p.evaluate(()=>$('plot').toDataURL());
  await p.click('#band');assert.notEqual(shade,await p.evaluate(()=>$('plot').toDataURL()));
  await p.click('#band');
  await p.locator('#seek').fill('1.66');await ready();
  for(let k=0;k<await modes.count();k++){
   await modes.nth(k).click();await ready();
   assert.equal(await p.locator('#modes [aria-pressed=true]').count(),1);
   assert.equal(await p.locator('#body tr').count(),2);
   assert.equal(await p.inputValue('#seek'),'1.66');
  }
  await p.click('#end');await ready();assert.equal(await p.inputValue('#seek'),'10');
  await p.click('#peak');await ready();
 }
 await p.setViewportSize({width:390,height:844});await ready();
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=390));
 await p.screenshot({path:resolve(process.env.W||out,'Movil.png'),fullPage:true});
 assert.deepEqual(errors,[]);console.log(n,'manos, 15 comparaciones, escritorio y móvil sin conexión');
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
