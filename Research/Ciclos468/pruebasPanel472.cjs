const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const { pathToFileURL } = require('node:url')
const path = require('node:path')
;(async () => {
  const browser = await chromium.launch({headless:true})
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror',e=>errors.push(e.message))
    page.on('request',r=>{if(!r.url().startsWith('file:')) errors.push(r.url())})
    await page.goto(pathToFileURL(path.resolve(__dirname,'Capilar472.html')).href)
    for (const width of [375,1220]) {
      await page.setViewportSize({width,height:860})
      for(let index=0;index<20;index++){
        await page.selectOption('select',{index})
        assert.equal(await page.locator('tbody tr').count(),8)
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
        if(index===0) assert.match(await page.locator('.focus').innerText(),/\/108/)
        if(index===1) assert.match(await page.locator('.focus').innerText(),/\/90/)
      }
    }
    await page.locator('a').last().click()
    await page.waitForURL('**/Relojes469.html')
    assert.deepEqual(errors,[])
    console.log('40 vistas sin desbordamientos ni solicitudes externas')
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
