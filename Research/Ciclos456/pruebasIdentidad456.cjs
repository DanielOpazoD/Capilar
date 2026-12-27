const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
  const browser=await chromium.launch({headless:true});
  try {
    const p=await browser.newPage({viewport:{width:375,height:800}});
    const requests=[],errors=[];
    p.on('pageerror',error=>errors.push(error.message));
    p.on('request',req=>requests.push(req.url()));
    const url=pathToFileURL(path.join(__dirname,'Identidad456.html')).href;
    await p.goto(url);
    assert.equal(await p.innerText('#outcome'),'Nunca alcanza el 90 %');
    assert.match(await p.innerText('#why'),/89,00 %/);
    await p.click('#one');
    assert.equal(await p.innerText('#outcome'),'6,00 s');
    assert.equal(await p.innerText('#level'),'127,12');
    const counts=await p.evaluate(()=>{
      const slider=document.getElementById('rest');
      const trace=document.getElementById('line').getAttribute('d');
      const out={inside:0,outside:0,never:0};
      for(let i=12712;i<=12800;i++){
        slider.value=String(i);
        slider.dispatchEvent(new Event('input'));
        const text=document.getElementById('outcome').textContent;
        if(text==='Nunca alcanza el 90 %')out.never++;
        else if(text==='Sin cruce en 10 s')out.outside++;
        else if(/^[0-9]+,[0-9]+ s$/.test(text))out.inside++;
        else throw Error('Salida inválida');
        if(trace!==document.getElementById('line').getAttribute('d'))throw Error('Cambió la curva');
      }
      return out;
    });
    assert.deepEqual(counts,{inside:63,outside:17,never:9});
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await p.click('#two');
    assert.equal(await p.innerText('#level'),'128,00');
    assert.deepEqual(requests,[url]);
    assert.deepEqual(errors,[]);
    console.log(counts);
  } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
