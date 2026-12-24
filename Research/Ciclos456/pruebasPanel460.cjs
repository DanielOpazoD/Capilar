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
    await page.goto(pathToFileURL(path.resolve(__dirname,'Capilar460.html')).href)
    for (const width of [375,1220]) {
      await page.setViewportSize({width,height:860})
      for(let index=0;index<7;index++){
        await page.selectOption('select',{index})
        assert.equal(await page.locator('tbody tr').count(),index<5?3:4)
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
        if(index===0) assert.match(await page.locator('.focus').innerText(),/31\/108/)
        if(index===6) assert.match(await page.locator('.focus').innerText(),/6\/36/)
      }
    }
    await page.click('a')
    await page.waitForURL('**/Identidad456.html')
    assert.deepEqual(errors,[])
    console.log('14 vistas sin desbordamientos ni solicitudes externas')
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
