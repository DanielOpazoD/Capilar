const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),url=require('node:url'),path=require('node:path');
const result=require('./Resultado.json'),confirm=require('./Confirmacion.json');
Object.assign(result.sets,{extra:confirm.sets.total,extraBase:confirm.sets.base,extraAlto:confirm.sets.alto});
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  for(const width of [375,768,1100]){
   const page=await browser.newPage({viewport:{width,height:1024},offline:true});
   const errors=[];page.on('pageerror',e=>errors.push(String(e)));
   await page.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
   assert.deepEqual(errors,[]);
   const groups=await page.locator('#bank option').evaluateAll(els=>els.map(e=>e.value));
   assert.equal(groups.length,14);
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
   for(const k of ['232','238','244','250']){
    await page.getByRole('button',{name:k}).click();
    const bars=await page.locator('#bars strong').allTextContents();
    assert.deepEqual(bars,[0,1,2,3,4,5,6,7].map(i=>{const z=result.sets['band'+i][k];return z.hit+' / '+z.positive}));
   }
   assert.equal(await page.locator('#green tr').count(),3);
   assert.equal((await page.locator('#missing strong').allTextContents()).reduce((s,v)=>s+(+v),0),480-result.sets.t2['250'].valid);
   assert.equal(await page.locator('#prob tr').count(),2);
   assert.equal(await page.locator('#plot polyline').count(),2);
   assert.equal(await page.locator('#safe tr').count(),4);
   await page.locator('#tick').fill('37');
   assert.match(await page.locator('#live').innerText(),/89,42/);
   await page.locator('#tick').fill('30');
   await page.selectOption('#bank','t2');
   assert.deepEqual(errors,[]);
   if(process.env.PREVIEW)await page.screenshot({path:path.resolve(process.env.PREVIEW,'vista'+width+'.png'),fullPage:true});
   for(const detail of await page.locator('summary').all())await detail.click();
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   console.log(width,'px · 14 grupos, 4 motores, óptica y motivos verificados');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
