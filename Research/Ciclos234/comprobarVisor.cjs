const {chromium}=require("playwright-core"), assert=require("node:assert/strict");
(async()=>{
  const b=await chromium.launch({channel:"chrome",headless:true});
  try {
    for(const width of [375,1100]){
      const p=await b.newPage({viewport:{width,height:850},offline:true});
      let errors=[];
      p.on('pageerror',e=>errors.push(e));
      await p.goto(require("url").pathToFileURL(process.argv[2]).href);
      await p.waitForFunction(()=>document.querySelector('video').readyState>1,null,{timeout:8000});
      for(const id of ['focus','release','last']){
        await p.click('#'+id);
        await p.waitForTimeout(150);
        for(const k of ['sat','color','gb','light']){
          await p.selectOption('#mode',k);
          const value=await p.locator('#value').innerText();
          assert(!/NaN|undefined/.test(value));
          assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth));
          assert.equal(await p.locator('#graph path[d*="NaN"]').count(),0);
          if(id==="release")assert.equal(await p.locator('#points circle').count(),0);
          if(id==="focus")assert((await p.locator('#points circle').count())>0);
        }
      }
      assert.deepEqual(errors,[]);console.log('Visor verificado a',width);await p.close();
    }
  } finally {await b.close()}
})();
