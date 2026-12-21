const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),url=require('node:url'),path=require('node:path');
const result=require('./Resultado.json');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  for(const width of [375,1100]){
   const page=await browser.newPage({viewport:{width,height:1000},offline:true});
   const errors=[];page.on('pageerror',e=>errors.push(String(e)));
   await page.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
   assert.deepEqual(errors,[]);
   const groups=await page.locator('#bank option').evaluateAll(els=>els.map(e=>e.value));
   assert.equal(groups.length,10);
   for(const name of groups){
    await page.selectOption('#bank',name);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const rows=await page.locator('#rows tr').evaluateAll(els=>els.map(r=>[...r.cells].map(t=>t.textContent)));
    assert.equal(rows.length,3);
    for(const cells of rows){
     const z=result.sets[name][cells[0]];
     assert.deepEqual([+cells[1],+cells[3],+cells[6],+cells[7]],[z.valid,z.hit,z.large,z.fp]);
    }
   }
   for(const k of ['220','226','232']){
    await page.getByRole('button',{name:k}).click();
    const bars=await page.locator('#bars strong').allTextContents();
    assert.deepEqual(bars,[0,1,2,3].map(i=>{const z=result.sets['t'+i][k];return z.hit+' / '+z.positive}));
   }
   assert.deepEqual(errors,[]);console.log('Panel verificado a',width);await page.close()
  }
 }finally{await browser.close()}
})();
