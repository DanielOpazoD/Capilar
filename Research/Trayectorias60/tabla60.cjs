const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {resolve}=require('node:path')
;(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
  const out=process.env.Y||resolve('../../../outputs/Capilar-60')
  const p=await browser.newPage({viewport:{width:1120,height:925}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  await p.context().setOffline(true)
  await p.goto(pathToFileURL(resolve(out,'Resultados.html')).href)
  await p.screenshot({path:resolve(out,'Tabla.png'),fullPage:true})
  for(let g=0;g<4;g++){
    await p.locator('#samples button').nth(g).click()
    const text=await p.innerText('#count')
    assert.ok(text.replaceAll('.','').startsWith(String([4344,3200,1144,4316][g])))
    for(let i=0;i<10;i++){
      await p.selectOption('#where',{index:i})
      assert.equal(await p.locator('#clocks tr').count(),11)
      assert.ok(await p.evaluate(()=>{
         let metric=data.clocks[choice===3?0:choice][$('where').value]
         let nums=Array.from(document.querySelectorAll('#room b')).map(x=>Number(x.innerText))
         return nums[0]+nums[1]+nums[2]===metric.n && nums[0]-nums[3]+nums[1]===metric.uno_o_mas
      }))
      assert.ok(!/NaN|undefined|Infinity/.test(await p.innerText('main')))
    }
    for(let z=0;z<4;z++){
      await p.selectOption('#mode',{index:z})
      assert.equal(await p.locator('.bar').count(),z===0?8:4)
      assert.ok(!/NaN|undefined|Infinity/.test(await p.innerText('main')))
    }
  }
  await p.setViewportSize({width:375,height:840})
  await p.locator('summary').first().click()
  assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
  if(process.argv[2]){
   await p.goto(pathToFileURL(resolve(process.argv[2])).href)
   await p.waitForFunction(()=>images.every(im=>im.naturalWidth>0))
   assert.equal(await p.locator('#strip img').count(),4)
   assert.ok((await p.innerText('header')).includes('Privado'))
   assert.equal(await p.locator('.clockrow').count(),0)
   assert.ok(!/NaN|undefined|Infinity/.test(await p.innerText('main')))
   await p.click('#next')
   assert.equal(await p.evaluate(()=>index),7)
   assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
   await p.setViewportSize({width:1150,height:900})
   await p.screenshot({path:resolve(out,'Revision-simulada.png'),fullPage:true})
  }
  assert.deepEqual(errors,[])
  console.log('Tabla local verificada en 16 combinaciones, 40 desgloses de los relojes y pantalla móvil. Visor personal probado con MP4 simulado:',!!process.argv[2])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
