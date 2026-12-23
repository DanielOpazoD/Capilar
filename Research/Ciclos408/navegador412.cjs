/* Pruebas de lectura sin servidor y a cuatro anchuras de pantalla. */
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const path=require("node:path");
const folder=process.env.SCREENSHOTS||require("node:os").tmpdir();
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true});
 try {
  for (const width of [1200,390,768,320]) {
   const pg=await browser.newPage({viewport:{width,height:920},offline:true});
   const errors=[];
   pg.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
   pg.on('pageerror',e=>errors.push(e.message));
   pg.on('request',r=>{if(!/^file:/.test(r.url()))errors.push('Conexión externa')});
   await pg.goto(pathToFileURL(path.resolve(process.argv[2]||"Capilar412.html")).href,{timeout:60000});
   assert.deepEqual(errors,[]);
   await pg.screenshot({path:path.join(folder,'capilar412-'+width+'.png'),fullPage:true,timeout:60000});
   const stats=await pg.evaluate(()=>{
    let n=0;
    const test=()=>{
     n++;
     if(document.body.scrollWidth>innerWidth) throw Error("Desborde de página");
     if(/undefined|NaN|Infinity/.test(document.body.innerText+$('plot').innerHTML+$('velocity').innerHTML))throw Error("Dato ausente");
     if(current?!selectedRows.length||$('inspect').hidden:!$('inspect').hidden)throw Error("Lectura sin selección");
     if($('cards').children.length!==4||!$('velocity').querySelector('svg'))throw Error("Falta el resumen");
    };
    function select(id,k){
      const el=$(id);el.value=k;
      if(el.value!==String(k)) throw Error("Opción inválida "+id);
      el.dispatchEvent(new Event("change"));test();
    }
    test();
    for(const id of ['series','range','arm','scene','axis','hand','batch','codec','band','filter']){
     const list=Array.from($(id).options,o=>o.value);
     for(const option of list)select(id,option);
     select(id,list[0]);
    }
    $('reset').click();
    if(!current||!rows.length) throw Error('Banco vacío');
    for(const direction of ['next','prev']){$(direction).click();test()}
    const arrival=rows.find(r=>r.T!==null);reset(arrival.key);
    const start=current;
    $('pair').click();test();
    if(current.case!=='detenida'||current.seed!==start.seed||current.crf!==start.crf)throw Error("Pareja de desenlace inválida");
    $('twin').click();test();
    if(current.case!=='detenida'||current.seed!==start.seed||current.crf===start.crf)throw Error("Pareja de compresión inválida");
    $('zoom').click();test();select('axis','color');select('axis','trace');select('axis','deficit');
    $('seeFp').click();test();
    if(selectedRows.some(r=>!r.models[3].fp)) throw Error("Filtro de alertas incorrecto");
    select('band','none');select('filter','useful');
    if(current||selectedRows.length)throw Error("Nula considerada útil");
    $('reset').click();test();
    if($('movie').options.length!==rows.length)throw Error("Restablecimiento incorrecto");
    return {n,rows:rows.length};
   });
   assert.deepEqual(errors,[]);
   console.log({width,...stats});
   await pg.close();
  }
 } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
