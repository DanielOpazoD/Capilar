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
    for (const width of [350, 1100]) {
      await page.setViewportSize({ width, height: 1000 })
      for (let i=0; i<4; i++) {
        await page.locator('nav button').nth(i).click()
        for (let j=0;j<4;j++) {
          await page.selectOption('#pair', String(j))
          await ready()
          assert.equal(await page.locator('#jump').isVisible(), j!==3)
          if (j!==3) await page.click('#jump')
          await page.click('#end')
          await ready()
          assert.ok(await page.evaluate(() => Array.from(document.querySelectorAll('video'))
            .every((v,k) => Math.abs(v.currentTime - pair[k].zero - 10) < .05)), 'alineación del video')
          assert.equal(await page.locator('#films video').count(), 2)
          assert.equal(await page.locator('#chart .trace').count(), await page.evaluate(() => pair.filter(r => r.trace).length))
          await clean()
        }
        for (const band of ['slow','fast','long','all']) {
          await page.selectOption('#band',band)
          await clean()
        }
      }
      await page.click('#failure')
      await ready()
      assert.ok(await page.locator('#episode').isVisible())
      assert.equal(await page.locator('#pair').inputValue(),'4')
      await clean()
      for(const g of ['0','1','2']) for(const c of ['1','3']){
        await page.selectOption('#chan',c)
        await page.selectOption('#gain',g)
        assert.equal(await page.locator('#clipping tr').count(),3)
        await clean()
      }
      await page.selectOption('#pair','2')
      await ready()
      await page.selectOption('#mode','d')
      assert.equal(await page.locator('.envelope').count(),0)
      await page.selectOption('#mode','p')
      assert.equal(await page.locator('.envelope').count(),await page.locator('.trace').count())
      await page.check('#hide')
      assert.equal(await page.locator('#answers').isVisible(),false)
      assert.equal(await page.locator('#seek').inputValue(),'0')
      await page.locator('#chart').click()
      assert.ok(await page.evaluate(() => frame > 75 && frame < 225))
      assert.ok(await page.evaluate(() => pair.every((r,i) => {
        if (!r.trace) return true
        const n = r.trace.end.filter(t => t <= frame/30+1e-8).length
        return document.getElementById('v'+i).textContent === (n ? pct(r.trace.p[n-1]) : '—')
      })), 'sin ventanas futuras')
      await page.click('#end')
      assert.equal(await page.locator('#answers').isVisible(),true)
      await page.uncheck('#hide')
      await page.locator('#seek').focus()
      await page.keyboard.press('Home')
      await page.click('#run')
      await page.waitForFunction(() => +document.getElementById('seek').value >= 5)
      await page.click('#run')
      await ready()
      assert.equal(await page.locator('#stress tr').count(),4)
      assert.equal(await page.locator('#drift tr').count(),2)
      await page.locator('summary').click()
      await clean()
      await page.locator('summary').click()
      await page.locator('#jump').click()
      await ready()
      await page.evaluate(() => scrollTo(0,0))
      if (process.env.CAPTURAS) {
        await page.screenshot({path:path.join(process.env.CAPTURAS,'ciclos108-'+width+'.png'),fullPage:true})
      }
    }
    assert.deepEqual(errors,[])
    console.log('Cuatro lotes, 34 clips, filtros, dos curvas, ventanas, sincronización y dos anchos verificados.')
  } finally {
    await browser.close()
  }
}
main().catch(err => { console.error(err); process.exitCode = 1 })
