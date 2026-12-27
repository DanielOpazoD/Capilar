const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const path=require("node:path");
const folder=process.env.SCREENSHOTS||require("node:os").tmpdir();
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true});
 try {
  for(const width of [1200,768,390,320]){
   const pg=await browser.newPage({viewport:{width,height:960}});
   const errors=[];
   pg.on("pageerror",e=>errors.push(String(e)));
   pg.on("request",r=>{if(!r.url().startsWith("file:"))errors.push(r.url())});
   await pg.goto(pathToFileURL(path.resolve(process.argv[2]||"Comparar.html")).href);
   let count=0;
   for(const study of [0,1]){
    await pg.getByRole("button").nth(study).click();
    for (const group of ["both","examen","replica"]){
     await pg.locator("#group").selectOption(group);
     for (const band of ["target","fast","six","seven","late"]){
      await pg.locator("#band").selectOption(band);
      assert.equal(await pg.locator(".row").count(),3+study);
      assert.equal(await pg.locator(".candidate strong").textContent(),study?"436R":"436");
      assert.equal(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
      assert.doesNotMatch(await pg.locator("main").innerText(),/undefined|NaN|Infinity/);
      if(band==="target"&&group==="both")await pg.screenshot({path:path.join(folder,'comparar-'+study+'-'+width+'.png'),fullPage:true});
      count++;
     }
    }
   }
   assert.deepEqual(errors,[]); console.log({width,count});await pg.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
