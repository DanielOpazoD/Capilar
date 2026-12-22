const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path');
const result=require('./Resultado.json'),report=require('./Informe287.json');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
 for(const width of [375,768,1200]){
  const page=await browser.newPage({viewport:{width,height:900},offline:true});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.goto(pathToFileURL(path.resolve('Panel.html')).href);
  await page.waitForSelector('#rows tr',{timeout:5000});
  assert.equal(await page.locator('#rows tr').count(),5);
  if(process.env.PREVIEW)await page.screenshot({path:path.resolve(process.env.PREVIEW,'vista'+width+'.png'),fullPage:true});
  for(const g of ['combined','t2','extra','total','oldSlow','old']){
    await page.selectOption('#bank',g);
    for(const [i,k] of ['244','256','274','280','286'].entries()){
      const r=result.sets[g][k],row=page.locator('#rows tr').nth(i);
      assert.equal(await row.locator('td').nth(3).innerText(),r.hit+' / '+r.valid);
      const all=result.sets[g.startsWith('old')?'old':g==='extra'?'extra':'total'][k];
      assert.equal(await row.locator('td').last().innerText(),String(all.fp+(g==='combined'?result.sets.extra[k].fp:0)));
    }
  }
  for(const [i,bank] of ['all','0','1'].entries()){
    const ref=report[['combined','main','confirm'][i]];
    await page.selectOption('#cohort',bank);
    for(const [k,n] of Object.entries({slow:[672,480,192][i],wrong:ref.misses,missing:Object.values(ref.first).reduce((a,b)=>a+b,0),extra:ref.extra.length,controls:[1248,1056,192][i],outside:ref.intervals.n-ref.intervals.inside,fp:ref.extra.filter(v=>v.fp).length})){
      await page.selectOption('#filter',k);
      assert.equal(await page.locator('#count').innerText(),n?'1 de '+n:'Sin casos');
      if(n){
        await page.selectOption('#layer','sources');
        await page.locator('#zoom').click();
        if(n>1){await page.locator('#next').click();await page.locator('#prev').click();}
        assert(await page.locator('#curve polyline').count()>0);
        await page.selectOption('#layer','combined');
      }
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      assert(!/NaN|undefined|null|__DATA__/.test(await page.locator('body').innerText()));
    }
  }
  for(const id of ['0','2','6','4']){
    await page.selectOption('#light',id);
    assert.equal(await page.locator('#sentinel polyline').count(),4);
    assert.equal(await page.locator('#past tr').count(),2);
  }
  assert.match(await page.locator('#past').innerText(),/7,078/);
  assert.deepEqual(errors,[]);
  console.log('Panel verificado',width);
  await page.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
