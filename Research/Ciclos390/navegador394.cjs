/* Comprueba el informe local en Chrome, sin servidor ni acceso a la red. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const path=require("node:path");
const dst=process.env.SCREENSHOTS||require("node:os").tmpdir();

(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true});
 try{
  for(const width of [1200,390]){
   const pg=await browser.newPage({viewport:{width,height:960},offline:true});
   const errors=[];
   pg.on('pageerror',e=>errors.push(e.message));
   pg.on('request',r=>{if(!/^file:/.test(r.url()))errors.push('Conexión externa')});
   await pg.goto(pathToFileURL(path.resolve(process.argv[2]||"Capilar394.html")).href,{timeout:60000});
   assert.deepEqual(errors,[]);
   await pg.screenshot({path:path.join(dst,'capilar394-'+width+'.png'),fullPage:true,timeout:60000});
   const visits=await pg.evaluate(small=>{
    let n=0;
    const check=()=>{
     n++;
     if(document.body.scrollWidth>innerWidth)throw Error('Desborde de página');
     if(/undefined|NaN|Infinity/.test(document.body.innerText+$('plot').innerHTML))throw Error('Dato ausente');
     if(!A||!B||A.seed!==B.seed||A.key===B.key)throw Error('Emparejamiento incorrecto');
     if(!A.valid&&A.curves.multi)throw Error('Predicción sobre perfil inválido');
     if(A.case==='nula'&&A.curves.target)throw Error('Porcentaje simulado de evento nulo');
     if(!document.querySelector('#plot svg'))throw Error('Falta gráfica');
    };
    check();
    for(const k of ['hand','light','motion','crf','event','contrast','view','group']){
     for(const item of $(k).options){
      if(item.disabled)continue;
      $(k).value=item.value;$(k).onchange();check();
     }
     $(k).selectedIndex=0;
     if($(k).options[0].disabled)$(k).selectedIndex=2;
     $(k).onchange();
    }
    for(const r of cases.filter((r,i)=>i%(small?23:7)===0||!r.valid)){
     choose(r,r.case==='nula'?'light':'case');check();
     if(A.key!==r.key)throw Error('Registro incorrecto');
    }
    for(const k of ['alarm','rescue','identical']){
     if($(k).hidden)continue;
     $(k).click();check();
     if(k==='alarm'&&!A.models[3].controlFP)throw Error('Alarma equivocada');
     if(k==='rescue'&&(!A.models[3].joint||A.models[0].joint))throw Error('Acierto equivocado');
     if(k==='identical'&&A.sha!==B.sha)throw Error('Huella distinta');
    }
    return n;
   },width<600);
   await pg.locator('#back').click();
   await pg.locator('#next').click();
   await pg.locator('#zoom').click();
   assert.equal(await pg.getAttribute('#zoom','aria-pressed'),'false');
   await pg.locator('#slider').press('Home');
   assert.equal(await pg.locator('#time').textContent(),'0,50 s');
   await pg.locator('#zoom').click();
   assert.equal(await pg.locator('#time').textContent(),'4,00 s');
   await pg.locator('#plot').click();
   await pg.locator('#variations summary').click();
   assert.equal(await pg.locator('#sweep button').count(),8);
   await pg.locator('#sweep button').nth(3).click();
   assert.equal(await pg.locator('#sweep button').nth(3).getAttribute('aria-pressed'),'true');
   await pg.locator('[data-group="1"]').click();
   assert.equal(await pg.locator('#group').inputValue(),'1');
   if(await pg.locator('#identical').isVisible()){
    await pg.locator('#identical').click();
    await pg.locator('#lab').evaluate(el=>el.scrollIntoView());
    await pg.screenshot({path:path.join(dst,'iguales394-'+width+'.png'),timeout:60000});
   }
   assert.deepEqual(errors,[]);
   console.log({width,visits});
   await pg.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
