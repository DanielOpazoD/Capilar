const assert = require('node:assert/strict')
const {chromium} = require('playwright')
const {pathToFileURL} = require('node:url')
const path = require('node:path')
;(async () => {
  const browser = await chromium.launch({headless:true})
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror',e=>errors.push(e.message))
    page.on('request',r=>{if(!r.url().startsWith('file:')) errors.push(r.url())})
    await page.goto(pathToFileURL(path.resolve(__dirname,'Identidad463.html')).href)
    for (const width of [375,1152]) {
      await page.setViewportSize({width,height:940})
      for(const mode of ['fijo','global','local']){
        await page.click('[data-case='+mode+']')
        const results = await page.evaluate(async()=>{
          const range = document.querySelector('#clock')
          const rows = []
          for (let i=0;i<=18;i++){
            range.value=i
            range.dispatchEvent(new Event('input'))
            const a=document.querySelector('#full'),b=document.querySelector('#partial')
            await Promise.all([a.decode(),b.decode()])
            rows.push({
              overflow:document.documentElement.scrollWidth>innerWidth,
              diff:document.querySelector('#diff').textContent,
              same:a.src===b.src,
              estimated:document.querySelector('#apparent').textContent
            })
          }
          return rows
        })
        assert(results.every(r=>!r.overflow))
        if(mode==='local')assert(results.every(r=>r.diff==='0'&&r.same))
        else assert(!results.at(-1).same&&results.at(-1).estimated.startsWith('14,'))
      }
    }
    assert.deepEqual(errors,[])
    console.log('114 estados correctos. Sin solicitudes externas.')
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
