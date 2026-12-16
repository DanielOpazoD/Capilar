const {chromium}=require('playwright-core')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
  const page=await browser.newPage({viewport:{width:1120,height:780}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  await page.route('https://**/*',r=>r.abort())
  for(const file of process.argv.slice(2)){
   await page.goto(pathToFileURL(path.resolve(file)).href)
   const n=await page.locator('#choice option').count()
   assert.equal(n,file.endsWith('Capilar32.html')?3:1)
   for(let j=0;j<n;j++){
    if(n>1)await page.selectOption('#choice',String(j))
    assert(await page.isVisible('#prior'))
    await page.click('#next')
    assert(!(await page.isVisible('#prior')))
    await page.click('#prev')
    assert(await page.isVisible('#prior'))
    await page.getByText('Pulpejo visible',{exact:true}).click()
    assert(await page.isVisible('#point'))
    if(n===3)assert(await page.isVisible('#truth'))
    if(n===3 && j<2)await page.getByText('T90 estimado',{exact:true}).click()
    if(n===3 && j===0 && process.env.PREVIEW)await page.screenshot({path:process.env.PREVIEW})
    const first=await page.inputValue('#slider')
    await page.click('#play')
    await page.waitForFunction(init=>document.getElementById('slider').value!==init,first)
    await page.click('#play')
    assert.equal(await page.textContent('#play'),'Reproducir')
    console.log(await page.textContent('#title'),await page.textContent('#read'))
   }
   await page.setViewportSize({width:390,height:820})
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
   await page.setViewportSize({width:1120,height:780})
  }
  assert.deepEqual(errors,[])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
