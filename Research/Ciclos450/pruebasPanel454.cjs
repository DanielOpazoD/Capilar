const {chromium}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,timeout:120000});
 try{
 const page=await browser.newPage({viewport:{width:1200,height:1000}});
 const errors=[],requests=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('request',e=>requests.push(e.url()));
 const url=pathToFileURL(path.resolve('Capilar454.html')).href;
 await page.goto(url);
 for(const [i,v] of [['0','6,0 s'],['1','7,5 s'],['2','8,5 s'],['3','Sin cruce']]){
   await page.selectOption('#ramp',{index:Number(i)});
   assert.equal(await page.innerText('#cam'),v);
 }
 for(const i of ['all','crf0','crf18','crf28','total']){
   await page.selectOption('#source',i);
   for(const j of ['_seis','_siete','_lentos','']){
      await page.selectOption('#band',j);
      assert.equal(await page.locator('tbody tr').count(),3);
      assert(!/NaN|undefined/.test(await page.innerText('#body')));
   }
 }
 const file=process.env.Z9+'/Serie-Capilar-450.json';
 assert(fs.existsSync(file));
 await page.setInputFiles('#file',file);
 await page.waitForFunction(()=>!document.querySelector('#zone').disabled);
 for(let i=0;i<13;i++){
   await page.selectOption('#zone',String(i));
   assert((await page.innerText('#status')).includes('pares útiles'));
 }
 await page.selectOption('#zone','6');
 assert.equal(await page.locator('#signalsPlot path[fill=none]').count(),2);
 await page.setViewportSize({width:375,height:800});
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.click('#clear');
 assert.equal(await page.locator('#signalsPlot path').count(),0);
 await page.setInputFiles('#file',{name:'x.json',mimeType:'application/json',buffer:Buffer.from('{"frames":1}')});
 await page.getByText('No se pudo verificar',{exact:false}).waitFor();
 assert.deepEqual(errors,[]);assert.deepEqual(requests,[url]);
 console.log('4 rampas, 20 combinaciones, 13 zonas, móvil, borrado, rechazo y cero solicitudes externas.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
