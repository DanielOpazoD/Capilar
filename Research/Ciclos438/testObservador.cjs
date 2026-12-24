const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const folder=process.env.SCREENSHOTS||require('node:os').tmpdir();
(async()=>{
const browser=await chromium.launch({channel:"chrome",headless:true});
try{
 const pg=await browser.newPage({viewport:{width:1200,height:850},acceptDownloads:true});
 const errors=[];
 pg.on("request",r=>{if(!r.url().startsWith('file:')&&!r.url().startsWith('data:')&&!r.url().startsWith('blob:'))errors.push(r.url().slice(0,70))});
 pg.on("pageerror",e=>errors.push(String(e)));
 pg.setDefaultTimeout(8000);
 await pg.goto(pathToFileURL(path.resolve(process.argv[2]||'Observador.html')).href);
 for(const width of [1200,390,320]){
  await pg.setViewportSize({width,height:850});
  await pg.waitForFunction(()=>document.querySelector('video').readyState>=2);
  assert.equal(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  await pg.screenshot({path:path.join(folder,'observador-'+width+'.png'),fullPage:true});
 }
 await pg.setViewportSize({width:1200,height:850});
 for(let i=0;i<12;i++){
  const begin=async()=>{
   await pg.click("#play");
   await pg.waitForFunction(()=>document.querySelector('video').currentTime>0 && !document.querySelector('video').paused);
   assert.equal(await pg.locator("#reply").isVisible(),false);
  };
  // Acortar únicamente esta prueba después de verificar que el códec reproduce cada clip.
  const skip=async()=>{
   await pg.evaluate(()=>{const film=document.querySelector("video");film.currentTime=film.duration-.08});
   await pg.waitForSelector('#reply',{state:'visible'});
  };
  assert.equal(await pg.locator("#results").isVisible(),false);
  if(i===1)await pg.check("#mode");
  await begin();
  if(i===0){
    await skip();await pg.fill("#seconds","-1");await pg.click("#save");
    assert.equal(await pg.locator("#error").isVisible(),true);await begin();
  }
  if(i===1){
    await pg.click('#tick');await pg.waitForTimeout(100);await pg.click('#tick');
    assert.equal(await pg.isDisabled("#tick"),true);
  }
  await skip();
  if(i%3===0){await pg.fill("#seconds","4,5");await pg.click("#save")}
  else if(i%3===1)await pg.click("#no");
  else await pg.click("#unsure");
 }
 assert.equal(await pg.locator("#body tr").count(),12);
 const [download]=await Promise.all([pg.waitForEvent("download"),pg.click("#export")]);
 const csv=fs.readFileSync(await download.path(),"utf8").trim().split(/\r?\n/);
 assert.equal(csv.length,13);
 assert.equal(new Set(csv.slice(1).map(l=>l.split(";")[1])).size,12);
 assert.equal(csv[1].split(";")[11],"2");assert.equal(csv[2].split(";")[2],"visible");
 assert.equal(csv.slice(1).filter(l=>!l.split(";")[5]).length,3);
 await pg.click("#reset");await pg.click("#again");await pg.waitForSelector("#trial");
 assert.equal(await pg.locator("#body tr").count(),0);assert.equal(await pg.isChecked("#mode"),false);
 assert.deepEqual(errors,[]);
 console.log("12 videos, 3 anchos, 2 métodos, 3 respuestas, repetición, CSV y reinicio verificados");
} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
