const { chromium } = require('playwright-core')
const assert = require('node:assert/strict')
const { join } = require('node:path')
const { pathToFileURL } = require('node:url')
;(async () => {
  const browser = await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
  try {
    const p=await browser.newPage({viewport:{width:1140,height:1024}})
    const errors=[]
    p.on('pageerror',e=>errors.push(e.message))
    await p.context().setOffline(true)
    await p.goto(pathToFileURL(join(process.env.O61,'Informe.html')).href)
    await p.screenshot({path:join(process.env.M,'informe.png'),fullPage:true})
    for(const tab of ['todos','examen','estres','replica']){
      await p.locator('#tab'+tab).click()
      for(const k of await p.locator('#group option').evaluateAll(ops=>ops.map(v=>v.value))){
        await p.locator('#group').selectOption(k)
        assert(!/NaN|undefined|Infinity/.test(await p.locator('#rows').innerText()))
        if (tab==='estres' && k==='sinReflejo') assert.match(await p.locator('#rows').innerText(),/Sin casos/)
        else assert.equal(await p.locator('#rows tr').count(),5)
      }
    }
    for(let i=0;i<17;i++){
      await p.locator('#cases').selectOption(String(i))
      await p.waitForFunction(()=>img.complete&&img.naturalWidth===768)
      await p.locator('#frame').press('End')
      assert((await p.locator('#time').innerText()).includes('9,80'))
    }
    await p.locator('#tabtodos').click()
    await p.locator('#group').selectOption('lentos')
    await p.locator('#cases').selectOption('0')
    await p.locator('#play').click()
    await p.waitForFunction(()=>+document.querySelector('#frame').value>=2)
    await p.locator('#play').click()
    await p.setViewportSize({width:390,height:850})
    await p.screenshot({path:join(process.env.M,'movil.png'),fullPage:true})
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    assert.deepEqual(errors,[])
    console.log('48 filtros, 17 secuencias, avance y móvil correctos')
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exit(1)})
