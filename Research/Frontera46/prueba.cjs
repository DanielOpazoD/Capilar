const { chromium } = require('playwright-core'), assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'), {resolve}=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--disable-background-timer-throttling']});
 try{
 const page=await browser.newPage({viewport:{width:1024,height:790}});
 let errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.goto(pathToFileURL(resolve(process.env.Y,'Prueba-humana.html')).href);
 assert.equal(await page.evaluate(()=>total),36);
 await page.click('#start');
 for(let i=0;i<5;i++){await page.waitForSelector('#reaction.lit',{timeout:6000});await page.waitForTimeout(185);await page.keyboard.press('Space')}
 await page.click('#start');await page.waitForFunction(()=>ready&&frames.length>2,null,{timeout:7500});
 await page.waitForTimeout(350);
 await page.keyboard.press('Space');await page.waitForTimeout(650);await page.click('#mark');
 await page.waitForSelector('#intro:not([hidden])');
 let r=await page.evaluate(()=>result.answers[0]);assert.equal(r.end.mode,'cuadro');assert.ok(r.end.s>r.started.s);console.log('Tiempos e inicio',r.started.s,r.end.s);
 await page.reload();assert.equal(await page.evaluate(()=>result.answers.length),1);
 await page.click('#start');await page.waitForFunction(()=>ready);await page.click('#skip');assert.equal(await page.evaluate(()=>result.answers.length),2);
 await page.setViewportSize({width:390,height:844});
 await page.click('#start');await page.waitForFunction(()=>ready);
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await page.evaluate(()=>{video.currentTime=video.duration-.1});await page.waitForFunction(()=>!$('none').disabled);
 await page.click('#none');assert.equal(await page.evaluate(()=>result.answers[2].reason),'no_volvio');
 await page.evaluate(()=>{
  for(let i=3;i<total;i++){
   const id=data.order[i],k=data.key[id];
   result.answers.push({id,reason:'volvio',started:{s:k.start,ms:500},end:{s:k.start+(k.t90??1),ms:1500,mode:'cuadro'},
    repeat:result.answers.some(r=>r.id===id)});
  }
  save();intro()
 });
 assert.equal(await page.evaluate(()=>state),'report');
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 const dl=page.waitForEvent('download');await page.click('#report .download');let file=await dl;
 assert.equal(require('fs').readFileSync(await file.path(),'utf8').trim().split('\n').length,37);
 assert.deepEqual(errors,[]);console.log('OK práctica, pulsaciones, pausa, persistencia, ausencia, exclusión, distribución, CSV y móvil');
 }finally{await browser.close()}
})().catch(e=>{console.log(e);process.exitCode=1})
