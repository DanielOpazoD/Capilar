const {chromium}=require("playwright"), assert=require("node:assert/strict"), {pathToFileURL}=require("node:url")
;(async()=>{
 const b=await chromium.launch({headless:true})
 try{
 const page=await b.newPage({offline:true}), errors=[]
 page.on("pageerror",e=>errors.push(e))
 await page.goto(pathToFileURL(process.cwd()+"/Capilar538.html").href)
 for(const width of [1080,390]){
 await page.setViewportSize({width,height:860})
 for (const bank of ['0','1']){
 await page.selectOption('#bank',bank)
 for(const k of ['corto','1','2','3','5']){
 await page.click('[data-k="'+k+'"]')
 assert.equal(await page.locator('button[aria-pressed="true"]').count(),1)
 assert.equal(await page.locator('.tile').count(),3)
 assert.equal(await page.locator('tbody tr').count(),(bank==='0'?6:2)+(k==='corto'?(bank==='0'?1:2):0))
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
 await page.selectOption('#method','sensible')
 assert.equal(await page.locator('.bar').count(),5)
 }}
 for (const i of ["0","1","2","3"]){await page.selectOption("#frame",i);assert(await page.evaluate(()=>document.querySelector("#photo").getAttribute("href").startsWith("data:image/png")))}
 assert.deepEqual(errors,[])
 console.log('Panel verificado')
 }finally{await b.close()}
})()
