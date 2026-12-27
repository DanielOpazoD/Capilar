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
  await p.goto(pathToFileURL(path.resolve(__dirname,'Relojes469.html')).href)
  let n=0, cells=0
  for(const width of [375,1220]){
   await p.setViewportSize({width,height:850})
   for(const h of ['31024006','31023008','31025012']){
    await p.selectOption('#hand',h)
    for(const c of ['llega','detenida']){
     await p.selectOption('#case',c)
     for(const q of ['0','18','28']){
      await p.selectOption('#codec',q)
      await p.waitForFunction(t=>document.body.dataset.ready===t,[h,c,q].join('_'),{timeout:3000})
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
      assert.equal(await p.locator('#map button').count(),49)
      assert.match(await p.locator('#target').innerText(), c==='detenida'?/^Sin cruce$/:/^\d+,\d\d s$/)
      if(h==='31023008'&&q==='0'&&c==='detenida') assert.match(await p.locator('#status').innerText(),/aparenta/)
      cells+=await p.evaluate(()=>{
       const enabled=[...document.querySelectorAll('#map button:enabled')]
       for(const b of enabled){
        b.click()
        const label=b.getAttribute('aria-label').split(' ').slice(0,2).join(' ')+' · '
        if(!document.querySelector('#selected').textContent.startsWith(label)
          ||b.getAttribute('aria-pressed')!=='true'
          ||document.querySelectorAll('#map button[aria-pressed="true"]').length!==1)
         throw Error('Selección errónea en '+label)
       }
       return enabled.length
      })
      n++
     }
    }
   }
  }
  assert.deepEqual(errors,[])
  assert.equal(n,36)
  console.log(n,'combinaciones y',cells,'selecciones verificadas sin red')
 }finally{await b.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
