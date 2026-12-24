const {chromium}=require('playwright')
const assert=require('node:assert/strict'),{pathToFileURL}=require('node:url'),path=require('node:path')
;(async()=>{
 const browser=await chromium.launch({headless:true})
 try {
 const page=await browser.newPage(),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 await page.goto(pathToFileURL(process.argv[2]||path.resolve(__dirname,'Capilar508.html')).href)
 const sample=await page.locator('#sample').textContent()
 if(!process.argv[2])assert.match(sample,/48 manos · 144 recuperaciones · 288 controles/)
 for(const width of [375,1280]){
 await page.setViewportSize({width,height:910})
 const result=await page.evaluate(()=>{
 const bad=[];let runs=0
 for(const a of ['','examen','replica','extra'])for(const b of ['target','all','near','after','prior'])for(const c of ['','0','18','28']){
 el('series').value=a;el('band').value=b;el('crf').value=c
 refresh()
 for(const f of ['','added','gain','long','wrong','fp','stop','none','loss','silent']){
     el('kind').value=f;choose()
     if((list.length&&el("twins").querySelectorAll("tr").length!==4)||!el('case').innerText||Number.isNaN(+v('pick'))||document.body.scrollWidth>innerWidth+1||document.body.innerText.match(/undefined|NaN|Infinity/))bad.push([a,b,c,f])
     runs++
 }}
 el('reset').click()
 return {bad,runs}
 })
 assert.deepEqual(result.bad,[])
 await page.locator('#next').click()
 await page.locator('#prev').click()
 assert.equal(await page.locator('#sample').textContent(),sample)
 console.log(width,result.runs)
 }
 assert.deepEqual(errors,[])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
