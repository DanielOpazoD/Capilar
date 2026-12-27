const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
;(async()=>{
  const browser=await chromium.launch({headless:true})
  try {
    const page=await browser.newPage()
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
    await page.goto(pathToFileURL(path.resolve(__dirname,'Capilar484.html')).href)
    assert.equal(await page.locator('#group option').count(),4)
    assert.equal(await page.locator('#filter option').count(),10)
    for(const width of [375,1250]){
      await page.setViewportSize({width,height:920})
      for(let g=0;g<4;g++){
        await page.selectOption('#group',{index:g})
        for(let f=0;f<10;f++){
          await page.selectOption('#filter',{index:f})
          assert.equal(await page.locator('tbody tr').count(),8)
          const score=await page.locator('#bars .chart.emph strong').innerText()
          if(f===0)assert(score.startsWith(['25/144','13/72','12/72','27/144'][g]))
          assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
          assert(await page.evaluate(()=>Array.from(document.querySelectorAll('.track')).every(t=>Math.abs(Array.from(t.children).reduce((s,c)=>s+parseFloat(c.style.width),0)-100)<0.001)))
          if(!g&&!f&&process.env.Z14)await page.screenshot({path:path.join(process.env.Z14,'informe'+width+'.png'),fullPage:true})
        }
      }
    }
    const download=page.waitForEvent('download')
    await page.locator('a[download]').click()
    assert.equal((await download).suggestedFilename(),'Seguimiento484.csv')
    await page.locator('a').first().click()
    await page.waitForURL('**/Trayectoria480.html')
    assert.deepEqual(errors,[])
    console.log('80 vistas, gráficos, descarga CSV y visor sin red verificados')
  } finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
