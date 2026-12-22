const {chromium}=require('playwright-core'), assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'), path=require('node:path');
const result=require('./Resultado.json');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  for(const width of [375,768,1200]){
   const page=await browser.newPage({viewport:{width,height:900},offline:true});
   const errors=[];
   page.on('pageerror',e=>errors.push(String(e)));
   await page.goto(pathToFileURL(path.resolve('Panel.html')).href);
   await page.waitForSelector('#results tr',{timeout:3000});
   assert.equal(await page.locator('#results tr').count(),6);
   const groups=await page.locator('#bank option').evaluateAll(v=>v.map(r=>r.value));
   for(const g of groups){
    await page.selectOption('#bank',g);
    for(const [j,id] of ['244','256','262','264','268','274'].entries()){
     const row=page.locator('#results tr').nth(j), ref=result.sets[g][id];
     assert.equal(await row.locator('td').nth(3).innerText(),ref.hit+' / '+ref.valid);
     const all=result.sets[g.startsWith('old')?'old':g==='extra'?'extra':'total'][id];assert.equal(await row.locator('td').last().innerText(),String(all.fp+(g==='combined'?result.sets.extra[id].fp:0)));
    }
   }
   await page.selectOption('#bank','t2');
   for(const item of await page.locator('#modes button').all()){
    await item.click();assert.equal(await page.locator('#case polyline').count(),6);
   }
   await page.locator('#modes button').nth(1).click();await page.locator('#codecs summary').click();assert.equal(await page.locator('#quality tr').count(),5);assert(await page.locator('#quality').innerText().then(v=>v.includes('Falso positivo')));
   await page.locator('#time').fill('18');assert.match(await page.locator('#stamp').innerText(),/5,00/);
   await page.locator('#time').fill('37');assert.match(await page.locator('#detail').innerText(),/Falso positivo/);
   await page.locator('#focus').click();
   assert.match(await page.locator('#caption').innerText(),/Pareja 303/);
   assert(await page.locator('#explain').isVisible());
   for(const bank of ['0','1']){
    await page.selectOption('#cohort',bank);
    for(const filter of ['fp','new','wrong','glove','bare','close','lost','all']){
     await page.selectOption('#filter',filter);
     if(filter==='lost'){const n=require('./Curvas.json').filter(p=>p.same&&p.bank==+bank).length;assert.equal(await page.locator('#count').innerText(),n?'1 de '+n:'Sin pares');}
     if(filter==='all')assert.equal(await page.locator('#count').innerText(),bank==='0'?'1 de 448':'1 de 192');
     for (const layer of ['original','measured','signal']){
      await page.selectOption('#layer',layer);
      if(await page.locator('#paircontent').isVisible()){
       assert.equal(await page.locator('#pairtable tr').count(),2);
       if(layer==='signal')assert.equal(await page.locator('#pair polyline').count(),2);
       if(await page.locator('#next').isEnabled()){
        await page.locator('#next').click();await page.locator('#prev').click();
       }
      }
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
     }
    }
   }
   await page.selectOption('#cohort','0');
   assert(!/NaN|undefined|null|__DATOS__/.test(await page.locator('body').innerText()));
   assert.deepEqual(errors,[]);
   if(process.env.PREVIEW)await page.screenshot({path:path.resolve(process.env.PREVIEW,'vista'+width+'.png'),fullPage:true});
   console.log(width,'panel verificado');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
