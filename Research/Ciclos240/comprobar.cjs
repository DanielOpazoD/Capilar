const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),url=require('node:url'),path=require('node:path');
const result=require('./Resultado.json');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  for(const width of [375,768,1100]){
   const page=await browser.newPage({viewport:{width,height:1024},offline:true});
   const errors=[];page.on('pageerror',e=>errors.push(String(e)));
   await page.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
   assert.deepEqual(errors,[]);
   const groups=await page.locator('#bank option').evaluateAll(els=>els.map(e=>e.value));
   assert.equal(groups.length,12);
   for(const name of groups){
    await page.selectOption('#bank',name);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name+' '+width);
    const rows=await page.locator('#rows tr').evaluateAll(els=>els.map(r=>[...r.cells].map(t=>t.lastChild.textContent)));
    assert.equal(rows.length,4);
    for(const cells of rows){
     const z=result.sets[name][cells[0].toLowerCase()];
     assert.deepEqual([+cells[1],+cells[3],+cells[6]],[z.valid,z.hit,z.fp]);
    }
   }
   await page.selectOption('#bank','total');
   for(const k of ['232','238','acuerdo','244']){
    await page.getByRole('button',{name:k}).click();
    const bars=await page.locator('#bars strong').allTextContents();
    assert.deepEqual(bars,[0,1,2,3].map(i=>{const z=result.sets['t'+i][k];return z.hit+' / '+z.positive}));
   }
   assert.deepEqual(await page.locator('#green td:last-child').allTextContents(),['188','767']);
   assert.equal((await page.locator('#missing strong').allTextContents()).reduce((s,v)=>s+(+v),0),651);
   assert.deepEqual(errors,[]);
   if(process.env.PREVIEW)await page.screenshot({path:path.resolve(process.env.PREVIEW,'vista'+width+'.png'),fullPage:true});
   for(const detail of await page.locator('summary').all())await detail.click();
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   console.log(width,'px · 12 bancos, 4 motores, óptica y motivos verificados');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
