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
  await page.goto(pathToFileURL(draft||path.resolve(__dirname,'Capilar496.html')).href)
  assert.equal(await page.locator('#group option').count(),4)
  assert.equal(await page.locator('#filter option').count(),9)
  const primary=draft?{}:JSON.parse(fs.readFileSync(path.join(__dirname,'Resultados496.json'),'utf8'))
  const numbers=draft?{}:JSON.parse(fs.readFileSync(path.join(__dirname,'Referencia496.json'),'utf8')).numeric
  for(const width of [375,1240]){
    await page.setViewportSize({width,height:935})
    const outcomes=await page.evaluate(draft=>{
      const bad=[],results=[]
      for(const g of ['','examen','replica','extra']){
        const group=document.querySelector('#group')
        group.value=g;group.dispatchEvent(new Event('change'))
        for(let i=0;i<9;i++){
          const filter=document.querySelector('#filter')
          filter.selectedIndex=i;filter.dispatchEvent(new Event('change'))
          for(const b of document.querySelectorAll('#range button')){
            b.click()
            const id=[g,i,b.dataset.key]
            const test=(k,ok)=>{if(!ok)bad.push([id,k])}
            test("retardo",document.querySelectorAll("#recall .timebox").length===4)
            test('tablas',document.querySelectorAll('tbody tr').length===14)
            test('ancho',document.documentElement.scrollWidth<=innerWidth)
            test('barras',Array.from(document.querySelectorAll('.track')).every(t=>{
              const w=Array.from(t.children).reduce((s,c)=>s+parseFloat(c.style.width),0)
              return !w||Math.abs(w-100)<.001
            }))
            test('boton',b.getAttribute('aria-pressed')==='true')
            if(!i)results.push({id,title:document.querySelector('.bar.emph strong').innerText,
                mae:document.querySelector('#error').innerText,fp:document.querySelector('#fp').innerText})
            const list=document.querySelector('#case')
            if(list.options.length){
              test('curva',!!document.querySelector('#chart circle'))
              test('numeros',!/(undefined|NaN|Infinity)/.test(document.querySelector('#lens').innerHTML))
              test('seleccion',!list.disabled&&list.value==='0')
            }else{
              test('vacio',list.disabled&&document.querySelector('#lens').hidden)
            }
          }
        }
      }
      return {results,bad}
    },Boolean(draft))
    assert.deepEqual(outcomes.bad,[])
    if(!draft)for(const {id,title,mae,fp} of outcomes.results){
      const study=primary[id[0]||'conjunto'].groups
      const r=study[{all:'total',band:'banda',out:'fuera'}[id[2]]]['496']
      assert(title.startsWith(r.useful+'/'+r.positive+' '),title)
      if(id[2]==='all'){
        const raw=numbers[id[0]||'total']['496'].maeAllActual
        assert.equal(mae,raw.toFixed(3).replace('.',',')+' s')
      }
      if(id[2]==='all')assert.equal(fp,r.controlFP+' / '+r.control)
    }
    await page.selectOption('#group','')
    await page.selectOption('#filter','0')
    await page.click('[data-key="all"]')
    for(let i=0;i<7;i++){
      await page.selectOption('#issue',{index:i})
      assert((await page.locator('#diagnosis').innerText()).length>15)
      assert(!/NaN|undefined/.test(await page.locator('#diagnosis').innerText()))
      if(await page.locator('#record option').count()>1)await page.selectOption('#record',{index:1})
    }
    await page.selectOption('#issue','f')
    assert(await page.locator('#case option').count()>1)
    await page.click('#next')
    assert.equal(await page.locator('#case').inputValue(),'1')
    await page.click('#prev')
    assert.equal(await page.locator('#case').inputValue(),'0')
    let prev=0
    for(let step=0;step<=3;step++){
       await page.click('[data-step="'+step+'"]')
       assert.equal(await page.locator('[data-step="'+step+'"]').getAttribute('aria-pressed'),'true')
       const n=await page.locator('#chart circle').count()
       assert(n>=prev)
       prev=n
    }
    assert(await page.locator('#chart text').count()>=6)
    assert.match(await page.locator('#summary').innerText(),/Resultado final de 496/)
    if(process.env.Z16)await page.screenshot({path:path.join(process.env.Z16,'panel'+width+'.png'),fullPage:true})
  }
  assert.deepEqual(errors,[])
  console.log('Panel verificado en 216 combinaciones de ancho, serie, filtro y banda, sin red ni desbordamientos')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
