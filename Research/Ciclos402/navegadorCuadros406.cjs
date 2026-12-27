const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome'})
 try{
  for(const width of [390,1200]){
   const page=await browser.newPage({viewport:{width,height:1000},offline:true})
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   await page.goto(pathToFileURL(path.resolve('Cuadros406.html')).href)
   await page.waitForFunction(()=>document.body.dataset.drawn)
   if(process.env.SCREENSHOTS)await page.screenshot({path:path.join(process.env.SCREENSHOTS,'cuadros-'+width+'.png'),fullPage:true})
   const stats=await page.evaluate(async()=>{
    const results=[]
    for(let i=0;i<data.length;i++){
      el.value=i;choose()
      for(let j=0;j<item.indices.length;j++){
        bar.value=j;await draw()
        if(document.body.dataset.drawn!==i+'-'+j||document.body.scrollWidth>innerWidth)throw Error('Render')
        if((item.sameMovie||item.indices[j]<item.firstDifferentFrame)&&$('diff').textContent!=='0,00 %')throw Error('Diferencia prematura')
      }
      results.push($('diff').textContent)
      $('swap').click()
      if(+el.value!==(i^1))throw Error('Selector de códec')
      $('swap').click()
      $('cross').click()
      if(item.indices[+bar.value]!==Math.round(item.T*30))throw Error('T90')
    }
    return results
   })
   assert.ok(stats.length>=2 && stats.length%2===0)
   assert.equal(stats[1],'0,00 %')
   assert.deepEqual(errors,[])
   console.log(width,stats)
   await page.close()
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
