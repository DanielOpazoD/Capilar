const {chromium}=require('playwright'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'), path=require('node:path');
(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
 for (let width of [1200,390,320]){
  const p=await browser.newPage({viewport:{width,height:880}});
  const errors=[];
  p.on('pageerror',e=>errors.push(String(e)));
  p.on('request',r=>{if(!r.url().startsWith('file:')) errors.push(r.url())});
  await p.goto(pathToFileURL(path.resolve('Capilar448.html')).href);
  assert.equal(await p.locator('#stops').innerText(),'23 / 64');
  assert.equal(await p.locator('#pairs tr').count(),2);
  for (const g of await p.locator('#group option').evaluateAll(a=>a.map(x=>x.value))){
    await p.selectOption('#group',g);
    assert.doesNotMatch(await p.locator('body').innerText(),/NaN|undefined|Infinity/);
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  await p.selectOption('#group','total');
  for(const b of await p.locator('#buttons button').all()) await b.click();
  assert.equal(await p.locator('#arrivals').innerText(),'32 / 64');
  assert.deepEqual(errors,[]);
  console.log(width,'OK');
  await p.close()
 }
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
