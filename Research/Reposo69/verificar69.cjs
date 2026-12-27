const {chromium}=require("playwright-core");
const {pathToFileURL}=require("node:url");
const path=require("node:path"),assert=require("node:assert/strict");
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  try{
    for(const width of [1280,768,390,320]){
      const page=await browser.newPage({viewport:{width,height:940}});
      const issues=[];page.on("pageerror",e=>issues.push(e.message));
      page.on("request",r=>{if(/^https?:/.test(r.url())) issues.push(r.url())});
      await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);
      if(width===1280||width===390)await page.screenshot({path:path.join(process.argv[3],"capilar"+width+".png"),fullPage:true});
      assert.equal(await page.locator("#first tr").count(),3);
      assert.equal(await page.locator("#second tr").count(),3);
      for(let i=0;i<3;i++){
        await page.selectOption("#case",String(i));
        await page.locator("#slider").press("End");
        assert.match(await page.locator("#clock").innerText(),/9,75/);
        assert.equal(await page.locator("#zones circle").count(),13);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
        assert.ok(await page.locator("#current").evaluate(e=>e.getAttribute('href').startsWith("data:image/png")));
        await page.locator("#current").evaluate(async(e)=>{const img=new Image();img.src=e.getAttribute("href");await img.decode()});
        assert.equal(await page.locator("#graph path").count(),4);
        await page.click("#play");await page.waitForFunction(()=>+document.querySelector("#slider").value>0&&+document.querySelector("#slider").value<37);
        await page.click("#play");
        assert.equal(await page.locator("#play").innerText(),"Reproducir");
      }
      assert.deepEqual(issues,[]);
      console.log(width,"ok");await page.close()
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
