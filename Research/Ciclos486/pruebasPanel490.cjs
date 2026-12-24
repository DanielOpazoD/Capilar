const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
const fs=require('node:fs')
;(async()=>{
 const browser=await chromium.launch({headless:true})
 const draft=process.argv[2]
 try{
  const page=await browser.newPage()
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  await page.goto(pathToFileURL(draft||path.resolve(__dirname,'Capilar490.html')).href)
  assert.equal(await page.locator('#group option').count(),5)
  assert.equal(await page.locator('#filter option').count(),10)
  const primary=draft?{}:JSON.parse(fs.readFileSync(path.join(__dirname,'Resultados490.json'),'utf8'))
  const secondary=draft?{}:JSON.parse(fs.readFileSync(path.join(__dirname,'Revision490.json'),'utf8'))
  for(const width of [375,1240]){
    await page.setViewportSize({width,height:935})
    for(let g=0;g<(draft?1:5);g++){
      await page.selectOption('#group',{index:g})
      for(let f=0;f<(draft?1:10);f++){
        await page.selectOption('#filter',{index:f})
        assert.equal(await page.locator('tbody tr').count(),14)
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
        assert(await page.evaluate(()=>Array.from(document.querySelectorAll('.track')).every(t=>Math.abs(Array.from(t.children).reduce((s,c)=>s+parseFloat(c.style.width),0)-100)<.001)))
        if(!f){
          if(!draft){
            const study=g===1?secondary.confirmacion:primary[['conjunto',null,'examen','replica','extra'][g]]
            const a=study.groups.banda[g===1?'490R':'490']
            assert((await page.locator('.bar.emph strong').innerText()).startsWith(a.useful+'/'+a.files+' '))
            assert.equal(await page.locator('#case option').count(),a.files)
          }
          if(!g&&process.env.Z15)await page.screenshot({path:path.join(process.env.Z15,'panel'+width+'.png'),fullPage:true})
          await page.click('#next')
          assert.equal(await page.locator('#case').inputValue(),'1')
          await page.click('#prev')
          assert.equal(await page.locator('#case').inputValue(),'0')
        }
        assert(await page.locator('#chart text').count()>=8)
        assert.equal(await page.locator('#summary .compare').count(),2)
      }
    }
  }
  assert.deepEqual(errors,[])
  console.log('Panel verificado en dos anchos, sin red ni desbordamientos')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
