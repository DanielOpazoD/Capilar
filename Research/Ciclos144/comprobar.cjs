// El laboratorio sólo necesita HTML y películas locales. El test usa Playwright.
const { chromium } = require('playwright-core')
const assert = require('node:assert/strict')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const { existsSync } = require('node:fs')

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: true,
  })
  try {
    const page = await browser.newPage()
    const failures = []
    page.on('pageerror', error => failures.push(error.message))
    page.on('request', request => {
      if (!request.url().startsWith('file:')) failures.push('Acceso externo')
    })
    await page.goto(pathToFileURL(path.resolve('Panel.html')).href)
    const ready = () => page.waitForFunction(() =>
      document.querySelectorAll('video').length === 2 &&
      Array.from(document.querySelectorAll('video')).every((v,i) =>
        v.readyState >= 2 && !v.seeking &&
        Math.abs(v.currentTime - clips[i].zero - frame/30) < .06))
    const clean = async () => {
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'desborde horizontal')
      assert.ok(await page.evaluate(()=>Array.from(document.querySelectorAll('.scroll')).every(x=>x.scrollWidth<=x.clientWidth+1)),'tabla ilegible')
      assert.doesNotMatch(await page.locator('main').innerText(), /NaN|undefined|Infinity/)
      assert.doesNotMatch(await page.locator('#chart').innerHTML(), /NaN|undefined|Infinity/)
    }
    const capture = async name => {
      await page.evaluate(() => scrollTo(0,0))
      if(process.env.CAPTURAS) await page.screenshot({path:path.join(process.env.CAPTURAS, name + '.png'), fullPage:true})
    }
    await ready()
    for (const width of [1100,350]){
      await page.setViewportSize({width,height:950})
      await page.locator('nav button').first().click()
      await ready()
      await capture('panel-'+width)
      for (let i=0;i<3;i++){
        await page.locator('nav button').nth(i).click()
        assert.equal(await page.locator('#bins article').count(),4)
        assert.equal(await page.locator('#tiles b').count(),4)
        assert.ok(existsSync(await page.locator('#csv').getAttribute('href')))
        const n=[6,9,3][i]
        assert.equal(await page.locator('#pair option').count(),n)
        for(let j=0;j<n;j++){
          await page.selectOption('#pair',String(j))
          assert.equal(await page.locator('#identical').isVisible(),i===0 && j===1)
          await ready()
          await clean()
          assert.equal(await page.locator('#decisions .flex').count(),10)
          for(let s=0;s<2;s++){
            await page.locator('#films button').nth(s).click()
            assert.equal(await page.locator('#chart .trace').count(),
                         await page.evaluate(()=>clips[side].blank?4:5))
            assert.equal(await page.locator('#jump').isDisabled(),await page.evaluate(()=>clips[side].ref==null))
            if (await page.locator('#jump').isEnabled()) await page.click('#jump')
            await page.selectOption('#mode',s?'deficit':'recover')
            await page.click('#end')
            await ready()
            assert.ok(await page.evaluate(()=>frame===300 && recent(clips[side])>=0))
            assert.ok(await page.evaluate(()=>clips.every((r,k)=>{
              const j=recent(r)
              const expected=points(Math.abs(r.deficit[0][j]-r.deficit[1][j]))
              return document.getElementById('delta'+k).textContent===expected
            })))
            assert.ok(await page.evaluate(()=>clips[side].deficit.every((x,k)=>
              document.getElementById('val'+k).textContent===pct(valueAt(x[recent(clips[side])])))))
            await clean()
          }
        }
        for(const g of ['all','slow','tail']){
          await page.selectOption('#band',g)
          assert.equal(await page.locator('#totals tr').count(),4)
          await clean()
        }
        for(const v of await page.locator('#subset option').evaluateAll(all=>all.map(x=>x.value))){
          await page.selectOption('#subset',v)
          assert.equal(await page.locator('#levels tr').count(),4)
          await clean()
        }
      }
      await page.selectOption('#mode','recover')
      await page.locator('nav button').first().click()
      await ready()
      await page.click('#zoom')
      await page.locator('#legend button').first().click()
      assert.equal(await page.locator('#chart .trace').count(),4)
      await page.locator('#legend button').first().click()
      await page.click('#zoom')
      await page.click('#chart')
      await ready()
      await page.click('#end')
      await page.click('#run')
      await page.waitForFunction(()=>frame>=5 && frame<295)
      await page.click('#run')
      await ready()
      assert.ok(await page.evaluate(()=>animation===null))
      await page.locator('summary').first().click()
      await clean()
      await page.locator('summary').first().click()
    }
    const extras=await page.locator('#more a').evaluateAll(xs=>xs.map(x=>x.getAttribute('href').split('#')[0]))
    assert.equal(extras.length,8)
    assert.ok(extras.every(x=>existsSync(x)))
    assert.deepEqual(failures,[])
    console.log('Tres bancos y 36 videos verificados en 350 y 1100 px. Curvas, filtros, datos y reproducción sincronizada.')
  } finally {
    await browser.close()
  }
}
main().catch(error=>{console.error(error);process.exitCode=1})
