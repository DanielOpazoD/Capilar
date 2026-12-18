const assert=require("node:assert/strict");
const {chromium}=require('playwright-core');
const {pathToFileURL}=require("node:url");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CAPILAR_CHROME||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless:true});
 try{
 for(const [j,file] of process.argv.slice(2).entries())for(const width of [1270,390]){
   const page=await browser.newPage({viewport:{width,height:980}});page.setDefaultTimeout(7000);
   const errors=[];
   page.on("pageerror",e=>errors.push(String(e)));page.on("request",req=>{if(/^https?:/.test(req.url()))errors.push('Recurso remoto')});
   await page.goto(pathToFileURL(file).href);
   const ready=async()=>page.waitForFunction(()=>imgs[idx]?.naturalWidth>0);
   await ready();
   assert.equal(await page.locator('#zone option').count(),13);
   assert.equal(await page.locator('#method option').count(),3);
   if(j===0){
     await page.screenshot({path:process.env.B+'/laboratorio'+width+'.png'});
     await page.locator('#study').screenshot({path:process.env.B+'/tabla'+width+'.png'});
     const n=await page.locator('#case option').count();assert(n>=9);
     assert(await page.isVisible("#audit"));
     assert((await page.locator("#auditFailure").textContent()).includes("191"));
     assert(await page.evaluate(()=>cases.some(c=>c.fp)&&cases.some(c=>c.new)));
     for(let k=0;k<n;k++){
       await page.selectOption('#case',String(k));await ready();
       assert(await page.evaluate(()=>s.gt.length===s.t.length&&s.p.length===s.gt.length&&s.p.every(v=>v.length===13)));
       for(const cmd of ['press','release','end']){await page.click('#'+cmd);await ready()}
       assert(await page.evaluate(()=>idx===s.t.length-1));
       assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
     }
     for(const mode of ['examen','camara','replica','all']){
      await page.selectOption('#cohort',mode);
      assert.equal(await page.locator('#rows tr').count(),6)
     }
     assert((await page.locator('#rows').textContent()).includes('13/384'));
     assert((await page.locator('#rows').textContent()).includes('15/1536'));
   }else{
      assert(await page.isVisible('#warning'));assert(!(await page.isVisible('#study')));
      assert(await page.evaluate(()=>!s.gt&&!s.T&&s.covered&&s.t.length>=5));
   }
   for(let i=0;i<13;i++)await page.selectOption('#zone',String(i));
   for(const m of ['fixed','raw','p'])await page.selectOption('#method',m);
   await page.click('#initial');await ready();await page.click('#play');await page.waitForFunction(()=>idx>=2);await page.click('#play');
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
   assert.doesNotMatch(await page.locator('main').innerText(),/NaN|undefined|Infinity/);
   assert.deepEqual(errors,[]);
   console.log(j?'Privado':'Laboratorio',width,'correcto');
   await page.close()
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
