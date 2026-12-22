const {chromium}=require('playwright-core'), assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'), path=require('node:path');
const result=require('./Resultado.json'), metrics=require('./Relojes.json');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  for(const width of [375,768,1100]){
   const page=await browser.newPage({viewport:{width,height:950},offline:true});
   const errors=[];
   page.on('pageerror',error=>errors.push(error.message));
   await page.goto(pathToFileURL(path.resolve('Panel.html')).href);
   const groups=await page.locator('#bank option').evaluateAll(items=>items.map(x=>x.value));
   assert.equal(groups.length,11);
   for(const k of groups){
    await page.selectOption('#bank',k);
    for(const [i,v] of ['244','256','262'].entries()){
     const tr=page.locator('#compare tr').nth(i);
     assert.equal(+(await tr.locator('td').nth(1).innerText()),result.sets[k][v].valid);
     assert.equal(+(await tr.locator('td').nth(4).innerText()),result.sets[k][v].large);
     const bar=page.locator('#bars div.lane').nth(i);
     assert.equal(await bar.locator('b').last().innerText(),result.sets[k][v].hit+' / '+result.sets[k][v].positive);
    }
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),[k,width].join(' '));
   }
   await page.locator('#moment').fill('24');
   assert.match(await page.locator('#current').innerText(),/6,50/);
   await page.locator('#moment').fill('37');
   assert.match(await page.locator('#current').innerText(),/89,42/);
   assert.equal(await page.locator('#secondary tr').count(),3);
   for(const k of ['confirm','exam']){
    await page.selectOption('#group',k);
    assert.equal(await page.locator('#diagram circle').count(),4);
    await page.locator('#selector').fill(String(metrics[k].hands));
    assert((await page.locator('#who').innerText()).includes('de '+metrics[k].hands+' '));
    await page.locator('#next').click();
    assert.equal(await page.locator('#selector').inputValue(),'1');
   }
   await page.selectOption('#bank','t2');
   while(await page.locator('details:not([open]) summary').count())await page.locator('details:not([open]) summary').first().click();
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert(!/NaN|undefined|null|__JSON__/.test(await page.locator('body').innerText()));
   assert.deepEqual(errors,[]);
   if(process.env.PREVIEW)await page.screenshot({path:path.resolve(process.env.PREVIEW,'vista'+width+'.png'),fullPage:true});
   console.log(width,groups.length,'grupos y dos experimentos de movimiento');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
