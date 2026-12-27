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
    assert.equal(await p.locator('#films video').count(),2)
    assert.equal(await p.locator('#jump').isVisible(),j!=='3')
    if(j!=='3')await p.locator('#jump').click()
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
   }
   for(const v of ['slow','fast','long','all']){
    await p.selectOption('#band',v)
    assert.ok(!/NaN|undefined|Infinity/.test(await p.locator('body').innerText()))
   }
  }
  assert.equal(await p.locator('#trap').isVisible(),true)
  for (const [id,f] of [['before',261],['tint',273],['issue',297]]) {
   await p.click('#'+id)
   assert.equal(await p.locator('#seek').inputValue(),String(f))
  }
  await p.locator('summary').click()
  assert.equal(await p.locator('#common tr').count(),7)
  await p.locator('summary').click()
  await p.selectOption('#pair','1')
  for(const j of ['1','2','0']){
    await p.selectOption('#demo',j)
    await p.waitForFunction(()=>Array.from(document.querySelectorAll('#frames video')).every(v=>v.readyState>=2))
    assert.equal(await p.locator('#frames video').count(),4)
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
  }
  await p.selectOption('#network','100')
  await p.selectOption('#zone',{index:13})
  await p.selectOption('#channel',{index:3})
  assert.equal(await p.locator('#optics polyline').count(),4)
  assert.ok(!/NaN|undefined/.test(await p.locator('#optics').innerHTML()))
  await p.click('#motion')
  await p.waitForFunction(()=>+document.getElementById('sync').value<50)
  await p.click('#motion')
  await p.selectOption('#challenge','both')
  assert.equal(await p.locator('#bars b').count(),5)
  await p.locator('#seek').focus()
  await p.keyboard.press('Home')
  await p.click('#run')
  await p.waitForFunction(()=>+document.getElementById('seek').value>=4)
  await p.click('#run')
  await p.screenshot({path:path.join(require('os').tmpdir(),'serie-capilar-'+width+'.png')})
 }
 assert.equal(await p.locator('#stress tr').count(),4);assert.deepEqual(errors,[])
 console.log('6 lotes, 60 muestras, reproducción, filtros y dos anchos verificados.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
