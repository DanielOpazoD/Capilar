const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),path=require('path')
;(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const p=await b.newPage()
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.goto('file://'+process.cwd()+'/Panel.html')
 for(const width of [350,1100]){
  await p.setViewportSize({width,height:1050})
  for(let i=0;i<6;i++){
   await p.locator('nav button').nth(i).click()
   for(const j of ['0','1','2','3']){
    await p.selectOption('#pair',j)
    await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>v.readyState>=2))
    assert.equal(await p.locator('video').count(),2)
    assert.equal(await p.locator('#jump').isVisible(),j!=='3')
    if(j!=='3')await p.locator('#jump').click()
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
   }
   for(const v of ['slow','fast','long','all']){
    await p.selectOption('#band',v)
    assert.ok(!/NaN|undefined|Infinity/.test(await p.locator('body').innerText()))
   }
  }
  await p.locator('summary').click()
  assert.equal(await p.locator('#common tr').count(),7)
  await p.locator('summary').click()
  await p.selectOption('#pair','1')
  await p.locator('#seek').focus()
  await p.keyboard.press('Home')
  await p.click('#run')
  await p.waitForFunction(()=>+document.getElementById('seek').value>=4)
  await p.click('#run')
  await p.screenshot({path:path.join(require('os').tmpdir(),'serie-capilar-'+width+'.png')})
 }
 assert.equal(await p.locator('#stress tr').count(),4);assert.deepEqual(errors,[])
 console.log('6 lotes, 48 muestras, reproducción, filtros y dos anchos verificados.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
