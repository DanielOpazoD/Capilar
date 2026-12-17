const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {resolve}=require('node:path')
;(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
  const out=process.env.U||resolve('../../../outputs/Capilar-59')
  const p=await browser.newPage({viewport:{width:1150,height:935}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  await p.context().setOffline(true)
  await p.goto(pathToFileURL(resolve(out,'Explorar.html')).href)
  const ready=()=>p.waitForFunction(()=>movie.readyState>=2&&!movie.seeking&&Math.abs(movie.currentTime-current.start-current.t[idx])<.015,null,{timeout:12000})
  await ready()
  await p.screenshot({path:resolve(out,'Vista.png'),fullPage:true})
  const img=id=>p.evaluate(k=>document.getElementById(k).toDataURL(),id)
  const frame=await img('frame')
  await p.click('#dots');assert.notEqual(frame,await img('frame'));await p.click('#dots')
  const map=await img('live')
  await p.click('#plus');await ready();assert.notEqual(map,await img('live'))
  await p.click('#minus');await ready();assert.equal(map,await img('live'))
  await p.click('#play');await p.waitForFunction(()=>idx>9);await p.click('#play')
  for(const id of ['1608002','1608024','1608018','1608025']){
   await p.selectOption('#hand',id)
   for(let b=0;b<2;b++){
    for(let pos=0;pos<4;pos++){
     await p.locator('nav button').nth(pos).click();await ready()
     assert.equal(await p.evaluate(()=>current.slot),pos===3?6+b:pos+3*b)
     assert.equal((await p.innerText('#est'))==='—',pos===3)
    }
    await p.click('#light')
   }
  }
  await p.setViewportSize({width:375,height:850})
  await p.click('summary')
  assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth))
  assert.deepEqual(errors,[])
  console.log('32 casos, reproducción, luz, mapas y control móvil correctos sin conexión')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
