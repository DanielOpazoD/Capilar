const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const path=require('node:path')

async function check(){
 const b=await chromium.launch({headless:true})
 try{
  const p=await b.newPage()
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  await p.goto(pathToFileURL(path.resolve(__dirname,'Contacto474.html')).href)
  for(const width of [375,1220]){
   await p.setViewportSize({width,height:870})
   for(let i=0;i<6;i++){
    await p.selectOption('select',{index:i})
    if(i===0)assert.match(await p.locator('#metrics').innerText(),/33,6 px/)
    assert.equal(await p.locator('svg image').count(),3)
    assert.equal(await p.locator('svg circle').count(),2)
    await p.locator('[type=checkbox]').uncheck()
    assert.equal(await p.locator('svg circle').count(),0)
    await p.locator('[type=checkbox]').check()
    assert(await p.evaluate(()=>{
      const slider=document.querySelector('[type=range]')
      for(let i=0;i<12;i++){
       slider.value=i
       slider.dispatchEvent(new Event('input'))
       const img=document.querySelectorAll('svg image')[1]
       if(!img.getAttribute('href').startsWith('data:image/png;base64,')||document.documentElement.scrollWidth>innerWidth)return false
      }
      return true
    }))
   }
  }
  assert.deepEqual(errors,[])
  console.log('12 escenas y 144 fotogramas comprobados sin red')
 }finally{await b.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
