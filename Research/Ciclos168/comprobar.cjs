const { chromium } = require('playwright-core')
const assert = require('node:assert/strict')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
async function main(){
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
  const errors=[]
  for(const width of [1120,375]){
   const page=await browser.newPage({viewport:{width,height:950}})
   page.on('pageerror',e=>errors.push(e.message))
   page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
   await page.goto(pathToFileURL(path.resolve('Panel.html')).href)
   assert.deepEqual(errors,[])
   assert.equal(await page.locator('#pick option').count(),96)
   for(const [idx,n] of [[0,864],[1,384],[2,96],[3,384]]){
    await page.locator('#bank button').nth(idx).click()
    assert((await page.locator('#cards').innerText()).includes('de '+n+' recuperaciones'))
    assert.equal(await page.locator('#table tr').count(),6)
   }
   await page.locator('summary').click()
   assert((await page.locator('#hand').innerText()).includes('manos'))
   await page.locator('summary').click()
   await page.locator('#prev').click()
   assert.equal(await page.locator('#pick').inputValue(),'95')
   await page.locator('#next').click()
   await page.locator('#side button').last().click()
   assert((await page.locator('#measurements').innerText()).includes('Sin cruce'))
   await page.locator('#cursor').press('End')
   assert.equal(await page.locator('#cursor').inputValue(),'37')
   const count=await page.evaluate(()=>{
    let count=0
    for(const side of document.querySelectorAll('#side button')){
     side.click()
     for(const input of document.querySelectorAll('#input button')){
      input.click()
      for(let j=0;j<96;j++){
       const pick=document.querySelector('#pick')
       pick.selectedIndex=j;pick.dispatchEvent(new Event('change'))
       const lines=document.querySelectorAll('#chart polyline')
       if(lines.length!==1&&lines.length!==3)throw Error('curvas')
       count+=lines.length===3
       if(/NaN|undefined|Infinity/.test(document.body.innerText+document.querySelector('#chart').innerHTML))throw Error('dato ausente')
      }
     }
    }
    return count
   })
   assert(count>0)
   await page.locator('#example').click()
   assert.equal(await page.locator('#input button').last().getAttribute('aria-pressed'),'true')
   assert.equal(await page.locator('#pairs tr').count(),4)
   assert.equal(await page.locator('#history .card').count(),3)
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
   assert.deepEqual(errors,[])
   await page.reload()
   if(process.env.SHOTS){
    await page.screenshot({path:path.join(process.env.SHOTS,width+'.png'),fullPage:true})
    await page.screenshot({path:path.join(process.env.SHOTS,width+'-inicio.png')})
    await page.locator('#explore').screenshot({path:path.join(process.env.SHOTS,width+'-curva.png')})
   }
   await page.close()
   console.log(width,count,'de 384 rutas con trayectoria')
  }
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
