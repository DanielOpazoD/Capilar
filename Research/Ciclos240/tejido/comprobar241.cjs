const {chromium}=require('playwright-core'), assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {resolve}=require('node:path');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome',args:['--disable-background-networking','--disable-sync','--disable-default-apps','--disable-breakpad']});
 try{
  for(const width of [390,1120]){
   const p=await browser.newPage({viewport:{width,height:920},offline:true});
   const errors=[];
   p.on('pageerror',e=>errors.push(String(e)));
   p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push('Solicitud externa')});
   await p.goto(pathToFileURL(resolve(process.argv[2])).href);
   assert.deepEqual(errors,[]);
   assert.equal(await p.locator('#matrix button').count(),25);
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   await p.locator('#matrix button').nth(3).click();
   assert.equal(await p.locator('#zone').textContent(),'Zona A4');
   await p.locator('#release').click();
   assert.equal(await p.locator('#overlay circle').count(),0);
   await p.locator('#ref').click();
   assert(await p.locator('#overlay circle').count()>12);
   for(const mode of ['1','2','3','0'])await p.selectOption('#mode',mode);
   await p.click('#end');
   await p.click('#prev');
   await p.click('#next');
   await p.click('#play');
   await p.waitForTimeout(700);
   await p.click('#play');
   const state=await p.evaluate(()=>[movie.readyState,movie.error?.message||null,seek.value,document.documentElement.scrollWidth]);
   console.log(width,state);
   assert.equal(state[1],null);
   assert(state[0]>0&&+state[2]>0);
   assert.deepEqual(errors,[]);
   await p.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
