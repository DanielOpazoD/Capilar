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
   for(const k of ['220','232','238']){
    await page.getByRole('button',{name:k}).click();
    const bars=await page.locator('#bars strong').allTextContents();
    assert.deepEqual(bars,[0,1,2,3].map(i=>{const z=result.sets['t'+i][k];return z.hit+' / '+z.positive}));
   }
   const windows=await page.locator('#windows tr').evaluateAll(els=>els.map(e=>[...e.cells].map(t=>t.textContent)));
   assert.equal(windows.length,4);
   for(const [i,k] of ['f25','f50','f100','238'].entries()){
     const v=k==='238'?result.sets.total[k]:result.fixed[k].total;
     assert.deepEqual([+windows[i][1],+windows[i][2],+windows[i][5]],[v.valid,v.hit,v.fp])
   }
   const ext=require('./Concordancia.json').groups.extra;
   const actual=await page.locator('#extra tr').evaluateAll(els=>els.map(r=>[...r.cells].map(t=>t.textContent)));
   assert.deepEqual(actual.map(v=>[+v[1],+v[3],+v[6]]),['232','238','consenso'].map(k=>[ext[k].valid,ext[k].hit,ext[k].fp]));
   assert.deepEqual(errors,[]);console.log('Panel verificado a',width);await page.close()
  }
 }finally{await browser.close()}
})();
