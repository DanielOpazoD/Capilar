const assert=require('node:assert/strict')
const {chromium}=require('playwright-core')
const {pathToFileURL}=require('node:url')
;(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
  const page=await b.newPage({viewport:{width:1220,height:930}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push(req.url())})
  await page.goto(pathToFileURL(process.argv[2]).href)
  await page.waitForFunction(()=>document.querySelector('#dist').textContent.length>0)
  await page.screenshot({path:process.argv[3],fullPage:true})
  const count=await page.locator('#case option').count()
  assert(count>=4)
  for(const width of [1200,390]){
   await page.setViewportSize({width,height:900})
   for(const key of ['total','usual','intenso']){
    await page.locator('[data-key='+key+']').click()
    assert.equal(await page.locator('[data-key='+key+']').getAttribute('aria-pressed'),'true')
   }
   for(let j=0;j<count;j++){
    await page.selectOption('#case',String(j))
    await page.locator('#next').click()
    await page.locator('#back').click()
    await page.locator('#play').click()
    await page.waitForTimeout(190)
    await page.locator('#play').click()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1))
   }
   if(width===390)await page.screenshot({path:process.argv[4],fullPage:true})
  }
  assert.deepEqual(errors,[])
  console.log('Informe local verificado',count,'ejemplos, dos tamaños, sin accesos externos')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
