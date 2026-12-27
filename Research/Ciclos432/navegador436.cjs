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
   await pg.goto(pathToFileURL(path.resolve(process.argv[2]||"Capilar436.html")).href,{timeout:60000});
   assert.deepEqual(errors,[]);
   await pg.screenshot({path:path.join(folder,'capilar436-'+width+'.png'),fullPage:true,timeout:60000});
   const stats=await pg.evaluate(()=>{
    let n=0;
    const test=()=>{
     n++;
     if(document.body.scrollWidth>innerWidth) throw Error("Desborde de página");
     if(/undefined|NaN|Infinity/.test(document.body.innerText+$('plot').innerHTML+$('calPlot').innerHTML))throw Error("Dato ausente");
     if(current?!selectedRows.length||$('inspect').hidden:!$('inspect').hidden)throw Error("Lectura sin selección");
     if($('cards').children.length!==4||!$('calPlot').querySelector('svg'))throw Error("Falta el resumen");
    };
    function select(id,k){
      const el=$(id);el.value=k;
      if(el.value!==String(k)) throw Error("Opción inválida "+id);
      el.dispatchEvent(new Event("change"));test();
    }
    test();
    for(const id of ['series','range','versions','risk','codingBand','subset','calCodec','axis','hand','batch','codec','band','filter']){
     const list=Array.from($(id).options,o=>o.value);
     for(const option of list)select(id,option);
     select(id,list[0]);
    }
    $('reset').click();
    if(!current||!rows.length) throw Error('Banco vacío');
    for(const direction of ['next','prev']){$(direction).click();test()}
    if(coding.length!==192)throw Error('Faltan pares de compresión');
    if($('codingCards').children.length!==4)throw Error('Faltan métricas de compresión');
    for(const id of ['lostPair','gainedPair']){
      if(!$(id).disabled){
       $(id).click();test();
       if(current.crf!=='18'||!!current.models[3].useful!==(id==='lostPair'))throw Error('Discordancia con CRF 18');
       $('twin').click();test();
       if(current.crf!=='28'||!!current.models[3].useful!==(id==='gainedPair'))throw Error('Discordancia con CRF 28');
      }
    }
    const arrival=rows.find(r=>r.T!==null);reset(arrival.key);
    const start=current;
    $('pair').click();test();
    if(current.case!=='detenida'||current.seed!==start.seed||current.crf!==start.crf)throw Error("Pareja de desenlace inválida");
    $('twin').click();test();
    if(current.case!=='detenida'||current.seed!==start.seed||current.crf===start.crf)throw Error("Pareja de compresión inválida");
    $('zoom').click();test();select('axis','color');select('axis','trace');select('axis','deficit');
    if(current.valid&&$('zoneBars').children.length!==13)throw Error('Faltan zonas');
    if($('calPlot').querySelectorAll('polyline').length!==2)throw Error('Falta referencia del pronóstico');
    const checkForecast=(band,crf,tag)=>{
     select('subset',band);select('calCodec',crf);select('series',tag);
     const a=rows.filter(r=>r.valid&&(!tag||r.tag===tag)&&(!crf||r.crf===crf)&&inBand(r,band));
     const observed=a.filter(r=>r.T!==null&&r.T>0&&r.T<8&&r.median430>0&&r.median430<8&&Math.abs(r.median430-r.T)<.5);
     const cells=Array.from($('calTable').querySelectorAll('tbody tr'));
     const totalCol=k=>cells.reduce((sum,tr)=>sum+Number(tr.cells[k].textContent),0);
     if(cells.length!==5||totalCol(1)!==a.length||totalCol(3)!==observed.length)throw Error('Previsión incoherente');
     if(cells.filter(tr=>Number(tr.cells[1].textContent)>0).length!==$('calPlot').querySelectorAll('circle').length)throw Error('Puntos del pronóstico incorrectos');
    };
    checkForecast('target','28','examen');checkForecast('late','18','replica');checkForecast('stop','','');checkForecast('','','');
    if(hit432({T:8,median430:7.9})||hit432({T:7.3,median430:7.8})||hit432({T:7.9,median430:8})||!hit432({T:7.3,median430:7.4}))throw Error('Definición del acierto');
    if(typeof current.same==='boolean'&&$('pairs').querySelectorAll('tbody tr').length!==4)throw Error('Faltan gemelos de compresión o desenlace');
    $('seeHits').click();test();
    if(selectedRows.some(r=>!r.models[3].joint))throw Error('Filtro de aciertos incorrecto');
    $('seeErrors').click();test();
    if(selectedRows.some(r=>r.models[3].joint))throw Error('Acierto marcado como error');
    $('seeFp').click();test();
    if(selectedRows.some(r=>!r.models[3].fp)) throw Error("Filtro de alertas incorrecto");
    select('band','none');select('filter','useful');
    if(current||selectedRows.length)throw Error("Nula considerada útil");
    $('reset').click();test();
    select('risk','high');
    if(selectedRows.some(r=>!r.valid||r.lost434<.5))throw Error('Filtro 434 incorrecto');
    $('reset').click();
    select('versions','20');
    if($('metrics').querySelectorAll('tbody tr').length!==20)throw Error('Faltan lectores');
    select('axis','gap');
    if(!$('plot').querySelector('svg')||!$('plot').textContent.includes('pp'))throw Error('Falta el residuo');
    select('axis','deficit');select('versions','4');
    if($('movie').options.length!==rows.length)throw Error("Restablecimiento incorrecto");
    if(added){
      $('seeNew').click();test();
      if(!current.models[3].fp||current.models[2].fp||$('axis').value!=='gap')throw Error('Alarma nueva incorrecta');
      if(added.case!=='nula'){
        $('pair').click();test();
        if(current.case===added.case||current.seed!==added.seed)throw Error('Gemelo de alarma incorrecto');
      }
    }
    return {n,rows:rows.length};
   });
   assert.deepEqual(errors,[]);
   console.log({width,...stats});
   await pg.close();
  }
 } finally {await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
