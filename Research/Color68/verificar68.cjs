const {chromium}=require('playwright-core');
const {pathToFileURL}=require('url');
const path=require('path');
const assert=require('node:assert/strict');

(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  try{
    for(const width of [1260,390,760,320]){
      const p=await browser.newPage({viewport:{width,height:width<600?845:920}});
      const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
      await p.goto(pathToFileURL(path.resolve(process.argv[2])).href);
      async function check(){
        assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'ancho '+width);
        assert.equal(await p.locator('#curve path').count(),3);
        await p.locator('#video').evaluate(e=>e.decode());
        assert.deepEqual(errors,[]);
      }
      await check();
      await p.screenshot({path:path.join(process.env.B,'visor'+width+'.png'),fullPage:true});
      const numbers=()=>p.locator('#swatches b').allTextContents();
      const before=await numbers(),time=await p.locator('#seconds').textContent();
      assert.equal(await p.locator('#markers circle').count(),13);
      await p.locator('[data-bit="2"]').click();
      const after=await numbers();assert.notEqual(before[0],after[0]);assert.equal(before[2],after[2]);assert.equal(time,await p.locator('#seconds').textContent());
      await p.locator('#stop').click();assert.match(await p.locator('#result').innerText(),/Sin cruce/);
      await p.locator('#cross').click();await p.selectOption('#zones','11');await p.selectOption('#channel','2');
      await p.locator('#detail').click();await check();
      await p.locator('#scrub').fill('0');assert.equal((await numbers())[0],'—');
      await p.locator('#play').click(); await p.waitForFunction(()=>+document.querySelector('#scrub').value>=1);
      await p.locator('#play').click();await p.locator('#dots').click();
      assert.equal(await p.locator('#markers circle').count(),0);
      for(const i of [1,2,3,4,0]){
        await p.selectOption('#case',String(i));await check();
        if(i===3)assert.match(await p.locator('#note').textContent(),/Falso positivo/);
      }
      await p.locator('summary').click();await check();await p.close();console.log(width,before,after,'OK')
    }
    if(process.argv[3]){
      const p=await browser.newPage({viewport:{width:390,height:844}});
      const errors=[];p.on('pageerror',e=>errors.push(e.message));
      await p.goto(pathToFileURL(path.resolve(process.argv[3])).href);
      assert.equal(await p.locator('.controls').isVisible(),false);
      assert.equal(await p.locator('#curve path').count(),2);
      assert.equal(await p.locator('.legend span:visible').count(),2);
      await p.selectOption('#zones','7');
      await p.locator('#scrub').fill('8');
      assert.equal(await p.locator('#swatches .chip').count(),2);
      assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      assert.deepEqual(errors,[]);
      console.log('Vista local de ejemplo sin referencia ideal ni T90 verificada.');
      await p.close();
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
