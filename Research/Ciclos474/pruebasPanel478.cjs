const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
;(async()=>{
 const browser=await chromium.launch({headless:true})
 try{
 const page=await browser.newPage()
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 await page.goto(pathToFileURL(path.resolve(__dirname,'Capilar478.html')).href)
 const n=await page.locator('select option').count()
 assert.equal(n,16)
 for(const width of [375,1220]){
   await page.setViewportSize({width,height:860})
   for(let index=0;index<n;index++){
     await page.selectOption('select',{index})
     assert.equal(await page.locator('tbody tr').count(),10)
     assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
     if(index===0)assert.match(await page.locator('tbody').first().innerText(),/5[\/]36/)
     if(index===8)assert.match(await page.locator('tbody').first().innerText(),/14[\/]72/)
   }
 }
 await page.locator('a').click()
 await page.waitForURL('**/Contacto474.html')
 assert.deepEqual(errors,[])
 console.log(2*n,'vistas y enlace verificados')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
