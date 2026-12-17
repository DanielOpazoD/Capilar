const { chromium } = require('playwright-core')
const assert = require('node:assert/strict')
const { join } = require('node:path')
const { pathToFileURL } = require('node:url')
;(async () => {
  const browser = await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
  try {
    const page = await browser.newPage({viewport:{width:1180,height:1040}})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    await page.context().setOffline(true)
    await page.goto(pathToFileURL(join(process.env.O62,'Informe.html')).href)
    await page.screenshot({path:join(process.env.E,'informe.png'),fullPage:true})
    let checks=0
    for(const set of ['initial','retrospective','union','fresh']) for(const key of ['todos','examen','estres','replica']){
      await page.locator('#study').selectOption(set)
      await page.locator('#tab'+key).click()
      const options=await page.locator('#group option').evaluateAll(opts=>opts.map(v=>v.value))
      for(const k of options){
        await page.locator('#group').selectOption(k)
        assert(!/NaN|undefined|Infinity/.test(await page.locator('body').innerText()))
        assert.equal(await page.locator('#scores tr').count(),4)
        checks++
      }
    }
    const total=await page.locator('#cases option').count()
    assert(total>0)
    for(let j=0;j<total;j++){
      await page.locator('#cases').selectOption(String(j))
      await page.locator('#frame').press('End')
      assert.equal(await page.locator('#time').innerText(),'9,80 s')
      assert.equal(await page.locator('#chart polyline').count(),2)
    }
    await page.locator('#tabtodos').click()
    await page.locator('#group').selectOption('lentos')
    await page.locator('#cases').selectOption('0')
    await page.locator('#play').click()
    await page.waitForFunction(()=>+document.getElementById('frame').value>=26)
    await page.locator('#play').click()
    await page.setViewportSize({width:390,height:850})
    await page.screenshot({path:join(process.env.E,'movil.png'),fullPage:true})
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    assert.deepEqual(errors,[])
    console.log(checks,'filtros y',total,'ejemplos. Reproducción y móvil correctos.')
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
