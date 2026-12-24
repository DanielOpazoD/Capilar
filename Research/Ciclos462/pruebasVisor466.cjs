const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const path=require('node:path')
;(async()=>{
 const b=await chromium.launch({headless:true})
 try{
 const p=await b.newPage()
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 await p.goto(pathToFileURL(path.resolve(__dirname,'Centro466.html')).href)
 for(const width of [375,1220]){
 await p.setViewportSize({width,height:850})
 for(let k=0;k<3;k++){
 await p.selectOption('select',{index:k})
 for(let i=0;i<19;i++){
 await p.locator('input').fill(String(i))
 await p.waitForFunction(t=>document.body.dataset.ready===t,k+'-'+i,{timeout:2500})
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 assert.match(await p.locator('#b').innerText(),/^\d+,\d\d px$/)
 }
 }
 }
 assert.deepEqual(errors,[])
 console.log("114 posiciones verificadas")
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
