const {chromium}=require("playwright"),assert=require("node:assert/strict"),path=require("node:path");
const {pathToFileURL}=require("node:url");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true});
 try{
  for(const width of [1200,768,390,320]){
   const pg=await browser.newPage({viewport:{width,height:930}});
   const err=[]; pg.on("pageerror",e=>err.push(String(e)));pg.on("request",r=>{if(!r.url().startsWith('file:'))err.push(r.url())});
   await pg.goto(pathToFileURL(path.resolve(process.argv[2]||"Capilar442.html")).href);
   assert.deepEqual(err,[]);assert.equal(await pg.locator("#sample option").count(),960);
   const check=async()=>{
    assert.deepEqual(err,[]);
    assert.ok(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    assert.doesNotMatch(await pg.locator("main").innerText(),/undefined|NaN|Infinity/);
   };
   await check();await pg.screenshot({path:path.join(process.env.SCREENSHOTS||require("os").tmpdir(),"panel442-"+width+".png"),fullPage:true});
   let n=0;
   for(const id of ["group","band","condition","crf","kind"]){
    for(const opt of await pg.locator("#"+id+" option").evaluateAll(os=>os.map(o=>o.value))){
     await pg.selectOption("#"+id,opt);await check();n++;
    }
    await pg.selectOption("#"+id,{index:0});
   }
   await pg.click('#reset');
   const original=await pg.inputValue('#sample');
   for(const id of ["next","prev","other","other","zoom","zoom","twin","twin"]){
    await pg.click('#'+id,{timeout:5000});await check();n++;
   }
   assert.equal(await pg.inputValue('#sample'),original);
   console.log({width,n});await pg.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
