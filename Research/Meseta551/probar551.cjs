const {chromium} = require("playwright");
const {pathToFileURL} = require("node:url");
const {resolve} = require("node:path");
const assert = require("node:assert/strict");
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
  const page=await browser.newPage(), errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{if(!r.url().startsWith("file:"))errors.push(r.url())});
  await page.goto(pathToFileURL(resolve(__dirname,"Meseta551.html")).href);
  for(const width of [1000,390,320]){
   await page.setViewportSize({width,height:960});
   await page.locator("#base").fill("3");
   assert.equal(await page.textContent("#local"),"2,05 s");
   assert.equal(await page.textContent("#start"),"2,76 s");
   assert.equal(await page.textContent("#restart"),"4,00 s");
   assert.equal(await page.locator("#graph path").count(),3);
   if(process.env.CAPTURAS)await page.screenshot({path:resolve(process.env.CAPTURAS,width+".png"),fullPage:true});
   await page.click("#toggle");
   assert.equal(await page.locator("#graph path").count(),1);
   assert.equal(await page.textContent("#restart"),"Pendiente");
   await page.locator("#base").fill("7");
   await page.click("#toggle");
   assert.equal(await page.textContent("#restart"),"8,00 s");
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  assert.deepEqual(errors,[]);
  console.log("OK · 3 anchos, dos cortes, 3 y 7 s, sin conexiones externas");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
