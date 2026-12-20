const { chromium } = require('playwright-core')
const assert = require('node:assert/strict')
const path = require('node:path')
const { pathToFileURL } = require('node:url')

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: true
  })
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', err => errors.push(err.message))
    await page.goto(pathToFileURL(path.resolve('Panel.html')).href)
    const ready = () => page.waitForFunction(() =>
      document.querySelectorAll('video').length === 2 &&
      Array.from(document.querySelectorAll('video')).every(v => v.readyState >= 2 && !v.seeking))
    const clean = async () => {
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'desborde horizontal')
      assert.ok(!/NaN|undefined|Infinity/.test(await page.locator('main').innerText()))
      assert.ok(!/NaN|undefined|Infinity/.test(await page.locator('#chart').innerHTML()))
    }
    await ready()
    await page.click('#landmark')
    await page.click('#checkTail')
    assert.equal(await page.locator('#fGrid svg').count(),2)
    assert.ok((await page.locator('#fGrid').innerText()).includes('Simulado'))
    for(const g of ['all','fixedAll','control','slowBefore','fixedSlow']){
      await page.selectOption('#group',g)
      assert.equal(await page.locator('#forecastStats tr').count(),3)
      await clean()
    }
    if(process.env.CAPTURAS)await page.locator('#forecastBox').screenshot({path:path.join(process.env.CAPTURAS,'tail.png')})
    for (const width of [350, 1100]) {
      await page.setViewportSize({ width, height: 1000 })
      for(const i of [0,1,2]){
        await page.locator('nav button').nth(i).click()
        assert.equal(await page.locator('#bins article').count(),4)
        assert.equal(await page.locator('#comparison').isVisible(), i===2)
        assert.equal(await page.locator('#swap tr').count(),4)
        assert.match(await page.locator('#swap tr').last().textContent(), /\d+,\d %/)
        assert.equal(await page.locator('#conflicts span').count(),[18,4,25][i])
        for(const scope of ['local','all']){
          await page.selectOption('#scope',scope)
          const count=scope==='all'?[16,4,23][i]:[16,2,0][i]
          assert.ok((await page.locator('#cost').textContent()).startsWith(count+' de '))
        }
        const n=[9,3,5][i]
        assert.equal(await page.locator('#pair option').count(),n)
        for(let j=0;j<n;j++){
          await page.selectOption('#pair',String(j))
          await ready()
          await clean()
          assert.equal(await page.locator('#chart .trace').count(),await page.evaluate(()=>pair.filter(traceFor).length))
          assert.equal(await page.locator('.zone').count(),26)
          await page.locator('#z0-9').click()
          assert.equal(await page.locator('#z1-9').getAttribute('aria-pressed'),'true')
          await page.selectOption('#channel',String(j%3))
          if (await page.locator('#jump').isVisible()) await page.click('#jump')
          await page.click('#end')
          await ready()
          assert.ok(await page.evaluate(()=>Array.from(document.querySelectorAll('video')).every((v,k)=>Math.abs(v.currentTime-pair[k].zero-10)<.06)),'sincronía')
          for(const m of ['trueRecovery','vote','recovery']){
            await page.selectOption('#mode',m)
            await clean()
          }
          assert.equal(await page.locator('#audit article').count(),2)
          assert.equal(await page.locator('#final .at').count(),10)
        }
        for(const g of ['middle','slow','all']){
          await page.selectOption('#band',g)
          assert.equal(await page.locator('#rows tr').count(),5)
          await clean()
        }
      }
      await page.locator('nav button').nth(0).click()
      await ready()
      await page.check('#hide')
      assert.equal(await page.locator('#answers').isVisible(),false)
      await page.click('#run')
      await page.waitForFunction(()=>+document.getElementById('seek').value>=6)
      await page.click('#run')
      assert.ok(await page.evaluate(()=>pair.every((r,i)=>{
        if (!r.trace) return true
        const n=r.trace.end.filter(t=>t<=frame/30+1e-8).length
        return document.getElementById('v'+i).textContent===(n?pct(r.trace['recovery'][n-1]):'—')
      })))
      await page.click('#end')
      assert.ok(await page.locator('#answers').isVisible())
      await page.uncheck('#hide')
      await page.click('summary')
      await clean()
      await page.click('summary')
      await page.click('#jump')
      await ready()
      await page.evaluate(()=>scrollTo(0,0))
      if(process.env.CAPTURAS)await page.locator('#maps').screenshot({path:path.join(process.env.CAPTURAS,'maps-'+width+'.png')})
      await page.evaluate(()=>scrollTo(0,0))
      if(process.env.CAPTURAS) await page.screenshot({path:path.join(process.env.CAPTURAS,'panel-'+width+'.png')})
    }
    assert.deepEqual(errors,[])
    console.log('Tres bancos, 34 clips, tres curvas, filtros y reproducción verificados en dos anchos.')
  }finally{await browser.close()}
}
main().catch(err=>{console.error(err);process.exitCode=1})
