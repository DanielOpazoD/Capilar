const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{resolve}=require('node:path');
(async()=>{
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
try{
 const p=await b.newPage({viewport:{width:1150,height:940}});
 const errors=[];p.on('pageerror',e=>errors.push(e.toString()));
 await p.goto(pathToFileURL(resolve(process.env.Y,'Explorar.html')).href);
 const ready=()=>p.waitForFunction(()=>[0,1].every(i=>{let v=$('video'+i);return v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-cases[selected].clips[i].start-Number($('time').value))<.02}),null,{timeout:11000});
 const fits=async()=>assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 for(let i=0;i<10;i++){
  await p.selectOption('#which',String(i));await ready();await fits();
  assert.equal(await p.locator('.cell').count(),50);
  if(i===0){
   assert.equal(await p.locator('figure circle').count(),50);
   await p.screenshot({path:resolve(process.env.Y,'Vista.png'),fullPage:true});
   const before=await p.locator('#heat0').textContent();
   await p.click('#light');assert.notEqual(await p.locator('#heat0').textContent(),before);
   await p.click('#tone');
   await p.click('#play');await p.waitForFunction(()=>Number($('time').value)>3.15);await p.click('#play');
   await p.locator('#time').fill('0');await ready();
   assert.equal(await p.locator('#answer0').textContent(),'Pendiente');
  }
  await p.click('#end');await ready();
  console.log(i,await p.locator('#answer0').textContent(),await p.locator('#answer1').textContent());
  if(i===6||i===7){
   assert.match(await p.locator('#answer1').textContent(),/falso/);
   await p.selectOption('#version','48B');
   assert.equal(await p.locator('#answer1').textContent(),'Sin cifra');
   assert.equal(await p.locator('circle[fill="#f3c086"]').count(),32);
   await p.selectOption('#version','47');
   assert.equal(await p.locator('#answer1').textContent(),'Sin cifra');
   await p.selectOption('#version','48');
  }
  if(i===8||i===9){
   await p.selectOption('#version','48B');
   if(i===8)assert.match(await p.locator('#answer1').textContent(),/falso/);
   await p.selectOption('#version','48C');
   if(i===8)assert.equal(await p.locator('#answer1').textContent(),'Sin cifra');
   if(i===9){
    assert.match(await p.locator('#answer0').textContent(),/ s$/);
    assert.equal(await p.locator('#answer1').textContent(),'Sin cifra');
   }
   await p.selectOption('#version','48T');
   if(i===8)assert.equal(await p.locator('#answer1').textContent(),'Sin cifra');
   await p.selectOption('#version','48');
  }
  if(i===3)assert.match(await p.locator('#answer1').textContent(),/falso/);
 }
 await p.selectOption('#which','0');
 for(const width of [800,681,390,320]){
  await p.setViewportSize({width,height:800});await ready();await fits();
  if(width===390)await p.screenshot({path:resolve(process.env.U,'movil.png'),fullPage:true});
 }
 assert.deepEqual(errors,[]);console.log('ok');
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
