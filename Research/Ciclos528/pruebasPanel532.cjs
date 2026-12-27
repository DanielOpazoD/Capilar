const {chromium}=require("playwright"), assert=require("node:assert/strict"), {pathToFileURL}=require("node:url")
;(async()=>{
 const b=await chromium.launch({headless:true})
 try {
 const p=await b.newPage({offline:true}),errors=[]
 p.on("pageerror",e=>errors.push(e))
 await p.goto(pathToFileURL(process.cwd()+"/Capilar532.html").href)
 for(const width of [1080,390]){
 await p.setViewportSize({width,height:840})
 for(const [k,n] of Object.entries({yes:4,same:14,cut:66,all:216})){
 await p.selectOption("#filter",k)
 assert.equal(await p.locator("#case option").count(),n)
 await p.click("#next")
 assert.equal(await p.locator("#case").inputValue(),"1")
 assert.equal(await p.locator("#plot polyline").count(),2)
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
 }
 }
 assert.equal(await p.locator("tbody tr").count(),9)
 assert.deepEqual(errors,[])
 console.log("Panel 532 verificado")
 }finally{await b.close()}
})()
