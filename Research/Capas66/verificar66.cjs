const {chromium}=require("playwright-core");
const {strict:assert}=require("assert");
const {pathToFileURL}=require("url");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CAPILAR_CHROME||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless:true});
 try{
 for(const [j,path] of process.argv.slice(2).entries()){
  for(const width of [1270,390]){
   const page=await browser.newPage({viewport:{width,height:993}});
   page.setDefaultTimeout(7000);
   const errors=[];
   page.on("pageerror",e=>errors.push(String(e)));
   page.on("request",r=>{if(/^https?:/.test(r.url()))errors.push("Solicitud de red")});
   await page.goto(pathToFileURL(path).href);
   const ready=async()=>page.waitForFunction(()=>imgs.length&&imgs[idx].naturalWidth>0);
   await ready();
   assert.equal(await page.locator('#tabs button').count(),7);
   if(j===0){
    await page.screenshot({path:process.env.B+'/demo'+width+'.png'});
    await page.locator('#scores').screenshot({path:process.env.B+'/scores'+width+'.png'});
    assert.equal(await page.locator('#case option').count(),8);
    for(let k=0;k<8;k++){
     await page.selectOption('#case',String(k));await ready();
     for(let i=0;i<7;i++){
      await page.locator('#tabs button').nth(i).click();
      assert.equal(await page.locator('#tabs button.active').count(),1);
      assert.equal(await page.evaluate(()=>idx>=0&&estimated.length===s.frames.length*7*40*24&&truth.length===estimated.length),true);
     }
     await page.click('#press');await ready();assert.equal(await page.textContent('#phase'),'Presión');
     await page.click('#release');await ready();
     await page.click('#end');await ready();
     assert.equal(await page.evaluate(()=>idx===s.times.length-1),true);
     if(k>=6){
      await page.click('#decision');await ready();
      assert.equal(await page.evaluate(()=>s.fp&&s.times[idx]<=s.decision+1e-6&&s.times[idx+1]>s.decision+1e-6),true);
      assert.equal(await page.evaluate(()=>s.held),k===6);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
     }
    }
    for(const mode of ['examen','camara']){
     await page.selectOption('#study',mode);assert.equal(await page.locator('#bars .bar').count(),7);
     assert.equal(await page.locator('#data tr').count(),5);
    }
   }else{
    assert.equal(await page.isVisible('#warning'),true);
    assert.equal(await page.isVisible('#model'),false);
    assert.equal(await page.isVisible('#scores'),false);
    await page.click('#inspect');assert.equal(await page.isVisible('#model'),true);
    assert.equal(await page.isVisible('#target'),true);
    assert.equal(await page.textContent('#comparison'),'Una imagen');
    assert.equal(await page.evaluate(()=>truth.length===estimated.length&&ch===1),true);
    for(let i=0;i<7;i++)await page.locator('#tabs button').nth(i).click();
    await page.click('#inspect');assert.equal(await page.isVisible('#model'),false);
   }
   await page.click('#initial');await ready();
   await page.click('#play');await page.waitForFunction(()=>idx>=2);
   await page.click('#play');
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
   assert.doesNotMatch(await page.locator('main').innerText(),/NaN|undefined|Infinity/);
   assert.deepEqual(errors,[]);
   console.log(j?'Inicio cubierto':'Ocho pares de mapas',width,'correcto');
   await page.close();
  }
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
