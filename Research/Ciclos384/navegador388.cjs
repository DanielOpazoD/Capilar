const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const path=require("node:path");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true});
 try{
  for(const width of [1200,390]){
   const pg=await browser.newPage({viewport:{width,height:960}});
   let errors=[];
   pg.on('pageerror',e=>errors.push(e.message));
   pg.on('request',r=>{if(!/^file:/.test(r.url()))errors.push('Conexión externa')});
   await pg.goto(pathToFileURL(path.resolve("Capilar388.html")).href,{timeout:60000});
   const visits=await pg.evaluate(small=>{
    let count=0;
    $('miss').click();assertVisible('30402014');
    $('alarm').click();
    if(!cases[$('clip').selectedIndex].final.fp)throw Error('Caso de alarma equivocado');
    function assertVisible(seed){if(cases[$('clip').selectedIndex].seed!==seed)throw Error('Mano equivocada')}

    for(const k of ['witness','codec']){
      for(const q of $(k).options){$(k).value=q.value;$(k).onchange();
        if(/undefined|NaN|Infinity/.test($('driftResult').innerText+$('survival').innerText))throw Error(k)
      }
      $(k).selectedIndex=0;$(k).onchange()
    }
    for(const b of $('bank').options){
      $('bank').value=b.value;init();
      for(const r of $('range').options){
        $('range').value=r.value;results();
        if(document.body.scrollWidth>innerWidth||/undefined|NaN|Infinity/.test(document.body.innerText))throw Error('Tabla o ancho de página');
      }
      for(const c of $('subset').options){
        $('subset').value=c.value;select();
        for (const i of Array.from($('clip').options).slice(0,small?1:8)){
          $('clip').value=i.value;plot();count++;
          if(/undefined|NaN|Infinity/.test($('chart').innerHTML+$('summary').textContent))throw Error('Curva');
        }
      }
    }
    return count
   },width<600);
   await pg.selectOption('#bank','principal');
   await pg.selectOption('#range','slow');
   await pg.locator('#next').click();
   assert.equal(await pg.locator('[data-match]').count(),4);
   await pg.locator('[data-match]').nth(1).click();
   assert.equal(await pg.getAttribute('[data-match="1"]','aria-pressed'),'true');
   await pg.locator('#zoom').click();
   assert.equal(await pg.getAttribute('#zoom','aria-pressed'),'false');
   await pg.locator('#zoom').click();
   await pg.screenshot({path:path.join(process.env.SCREENSHOTS||require("node:os").tmpdir(),'capilar388-'+width+'.png'),fullPage:true,timeout:60000});
   assert.deepEqual(errors,[]);
   console.log({width,visits});
   await pg.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
