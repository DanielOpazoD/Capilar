const {chromium}=require('playwright-core'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const p=await b.newPage()
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto('file://'+process.cwd()+'/Panel.html')
 assert.equal(await p.locator('#twins tr').count(),2)
 let checked=0
 for(const width of [320,1080]){
  await p.setViewportSize({width,height:990})
  for(const pair of ['0','1'])for(const clip of ['1','0']){
   await p.selectOption('#case',pair);await p.selectOption('#clip',clip)
   await p.waitForFunction(()=>document.querySelector('video').readyState>=2)
   for(const zone of ['0','7','12','-1'])for(const h of ['0','1','2']){
     await p.selectOption('#zone',zone);await p.selectOption('#horizon',h)
     await p.locator('#next').click()
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
     assert.equal(await p.locator('polyline').count(),3)
     assert.ok(!/NaN|undefined/.test(await p.locator('body').innerText()))
     checked++
   }
   await p.locator('#jump').click()
   assert.equal((await p.locator('#actual').innerText())==='Sin cruce',clip==='1')
  }
  for(const group of ['inversion','testigo','prueba','slow','main']){
   await p.selectOption('#group',group)
   assert.equal(await p.locator('#summary tr').count(),3)
  }
  await p.locator('#bar').focus();await p.keyboard.press('Home')
  await p.locator('#play').click()
  await p.waitForFunction(()=>+document.getElementById('bar').value>1)
  await p.locator('#play').click()
  await p.locator('#jump').click()
  await p.waitForFunction(()=>document.querySelector('video').readyState>=2)
  assert.ok(await p.evaluate(()=>document.querySelector('img').naturalWidth>0))
  await p.screenshot({path:require('os').tmpdir()+'/capilar81-'+width+'.png'})
 }
 assert.deepEqual(errors,[])
 console.log('Panel, video, filtros y',checked,'combinaciones comprobadas')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
