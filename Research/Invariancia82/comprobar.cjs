const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),path=require('path')
;(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const p=await b.newPage()
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto('file://'+process.cwd()+'/Panel.html')
 for(const width of [330,1080]){
  await p.setViewportSize({width,height:1020})
  for(const k of ['0','1','2','3','4']){
   await p.selectOption('#example',k)
   const count=['2','3'].includes(k)?3:2
   assert.equal(await p.locator('video').count(),count)
   await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>v.readyState>=2))
   await p.locator('#slider').focus()
   await p.keyboard.press('Home')
   await p.locator('#next').click()
   assert.equal(await p.locator('#slider').inputValue(),'1')
   await p.locator('#prev').click()
   await p.locator('#play').click()
   await p.waitForFunction(()=>+document.getElementById('slider').value>=3)
   await p.locator('#play').click()
   assert.equal(await p.locator('#jump').isVisible(),k!=='2')
   if(k!=='2')await p.locator('#jump').click()
   await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>!v.seeking && v.readyState>=2))
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
   if(k==='0')await p.screenshot({path:path.join(require('os').tmpdir(),'capilar82-'+width+'.png')})
   for(const g of ['all','long','fast','slow']){
    await p.locator('[data-group='+g+']').click()
    assert.equal(await p.locator('#rows tr').count(),2)
    assert.ok(!/NaN|undefined|Infinity/.test(await p.locator('body').innerText()))
   }
  }
 }
 assert.deepEqual(errors,[])
 console.log('OK. 5 escenarios, 12 videos, 4 filtros y 2 tamaños.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
