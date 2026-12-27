const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 const out=process.env.Q||resolve('../../../outputs/Capilar-57');
 try{
  const p=await b.newPage({viewport:{width:1180,height:1000}}),errors=[];
  p.on('pageerror',e=>errors.push(e.toString()));
  await p.context().setOffline(true);
  await p.goto(pathToFileURL(resolve(out,'Gradientes.html')).href);
  assert.equal(await p.locator('#cards article').count(),3);
  const snapshot=()=>p.evaluate(() => document.querySelector('canvas').toDataURL());
  await p.screenshot({path:resolve(out,'Densidad.png'),fullPage:true});
  for(let i=0;i<4;i++){
   await p.selectOption('#case',String(i));
   for(let j=0;j<4;j++){
    await p.locator('#grids button').nth(j).click();
    assert.deepEqual(await p.evaluate(()=>group.map(x=>x.ids.length)),Array(3).fill([25,49,49,81][j]));
    let views=new Set();
    for(let k=0;k<4;k++){
     await p.locator('#fields button').nth(k).click();views.add((await snapshot()).length);
    }
    assert.equal(views.size,4);
   }
  }
  await p.locator('#seek').fill('3.22');let a=await snapshot();
  await p.click('#points');assert.notEqual(a,await snapshot());a=await snapshot();
  await p.click('#arrows');assert.notEqual(a,await snapshot());await p.click('#points');
  await p.click('#play');await p.waitForFunction(()=>t()>3.4);await p.click('#play');
  await p.click('#end');assert.equal(await p.inputValue('#seek'),'10');
  await p.click('#peak');await p.setViewportSize({width:390,height:844});
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=390));
  await p.screenshot({path:resolve(process.env.W||out,'Gradientes-movil.png'),fullPage:true});
  assert.deepEqual(errors,[]);console.log('64 comparaciones en tres paneles, reproducción y móvil sin conexión');
 }finally{await b.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
