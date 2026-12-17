const { chromium }=require('playwright-core')
const assert=require('node:assert/strict')
const { pathToFileURL }=require('node:url')
const { resolve }=require('node:path')
;(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
 try{
  const out=process.env.D||resolve('../../../outputs/Capilar-58')
  const p=await browser.newPage({viewport:{width:1190,height:1020}})
  const issues=[]
  p.on('pageerror',e=>issues.push(e.toString()))
  await p.context().setOffline(true)
  await p.goto(pathToFileURL(resolve(out,'Explorar.html')).href,{timeout:90000})
  const ready=()=>p.waitForFunction(()=>movie.length===3&&movie.every((v,i)=>v.readyState>=2&&!v.seeking&&Math.abs(v.currentTime-items[i].start-now())<.012),null,{timeout:20000})
  await ready()
  await p.screenshot({path:resolve(out,'Vista.png'),fullPage:true})
  const capture=id=>p.evaluate(k=>document.getElementById(k).toDataURL(),id)
  assert.equal(await p.locator('article').count(),3)
  const map=await capture('mesh0'),picture=await capture('frame0')
  await p.click('#dots');assert.ok(picture!==await capture('frame0'));await p.click('#dots')
  await p.locator('#map button').nth(1).click()
  assert.ok(map!==await capture('mesh0'))
  const start=await p.evaluate(()=>now())
  await p.click('#play');await p.waitForFunction(t=>now()>t+.1,start)
  await p.click('#play');await ready()
  for(let j=0;j<5;j++){
    await p.selectOption('#case',String(j));await ready()
    for(let h of [1,0]){
      await p.locator('#light button').nth(h).click()
      await ready()
      await p.evaluate(()=>{stop();$('time').value=(example.stop+example.resume)/2;draw()});await ready()
      assert.ok((await p.textContent('#story')).includes('mismas imágenes'))
      await p.click('#end');await ready()
      assert.equal(await p.textContent('#stamp'),'10,00 s')
    }
  }
  await p.setViewportSize({width:390,height:844});await p.selectOption('#case','1');await ready()
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
  assert.equal(await p.locator('.bad').count(),2)
  await p.screenshot({path:resolve(process.env.B||out,'Movil.png'),fullPage:true})
  assert.deepEqual(issues,[])
  console.log('Visor sin conexión · 30 videos, pausa, lectura, reproducción y móvil correctos')
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
