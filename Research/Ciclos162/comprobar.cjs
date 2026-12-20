const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const path=require('node:path')
const {pathToFileURL}=require('node:url')

async function main(){
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
  const page=await browser.newPage()
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  await page.goto(pathToFileURL(path.resolve('Panel.html')).href)
  assert.equal(await page.locator('#pick option').count(),96)
  for(const width of [1120,375]){
    await page.setViewportSize({width,height:950})
    for(const [index,n] of [[0,864],[1,384],[2,96],[3,384]]){
      await page.locator('#banks button').nth(index).click()
      assert((await page.locator('#cards').innerText()).includes('de '+n+' recuperaciones'))
    }
    await page.locator('summary').click()
    assert((await page.locator('details').innerText()).includes('mediciones compartidas'))
    assert.equal(await page.locator('#backing tr').count(),3)
    assert.equal(await page.locator('#stable tr').count(),4)
    assert((await page.locator('#incident').innerText()).includes('8000074'))
    await page.locator('summary').click()
    await page.locator('#tick').press('End')
    assert((await page.locator('#count').innerText()).includes('10,000 s'))
    await page.locator('#tick').press('Home')
    await page.locator('#prev').click()
    assert.equal(await page.locator('#pick').inputValue(),'95')
    await page.locator('#next').click()
    await page.locator('#side button').last().click()
    assert((await page.locator('#outcomes').innerText()).includes('Sin cruce'))
    await page.locator('#mode button').last().click()
    await page.locator('#mode button').nth(1).click()
    await page.locator('#cursor').press('End')
    await page.locator('#side button').first().click()
    await page.locator('#mode button').first().click()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    const rows=await page.evaluate(()=>{
     let n=0
     for(let j=0;j<96;j++){
       document.querySelector('#pick').selectedIndex=j
       document.querySelector('#pick').dispatchEvent(new Event('change'))
       if(document.querySelectorAll('#plot polyline').length===2)n++
       if(/undefined|NaN|Infinity/.test(document.body.innerText))throw Error('dato ausente')
     }
     return n
    })
    assert(rows>0)
    await page.locator('#example').click()
    assert.equal(await page.locator('#stages tr').count(),3)
    assert.equal(await page.locator('#codecs tr').count(),2)
    assert.equal(await page.locator('#clocks tr').count(),5)
    await page.locator('#pick').selectOption('0')
    await page.locator('#banks button').first().click()
    if(process.env.SHOTS)await page.screenshot({path:path.join(process.env.SHOTS,width+'.png'),fullPage:true})
    console.log(width,rows,'pares representados')
  }
  assert.deepEqual(errors,[])
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
