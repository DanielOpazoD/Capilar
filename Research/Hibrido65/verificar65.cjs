const {chromium}=require('playwright-core');
const {strict:assert}=require('assert');
const {pathToFileURL}=require('url');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CAPILAR_CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 try{
 for(const width of [1240,390]){
  const page=await browser.newPage({viewport:{width,height:938}});
  page.setDefaultTimeout(7000);
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Solicitud externa')});
  await page.goto(pathToFileURL(process.argv[2]).href);
  const ready=async()=>page.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>v.readyState>=2&&v.videoWidth>0&&!v.seeking));
  await ready();
  assert.equal(await page.locator('#case option').count(),5);
  assert.equal(await page.locator('#arm option').count(),3);
  assert.equal(await page.locator('.cross:visible').count(),2);
  await page.screenshot({path:process.env.B+'/pantalla'+width+'.png'});
  for(let i=0;i<5;i++){
   await page.selectOption('#case',String(i));await ready();
   for(let j=1;j<=3;j++){
    await page.selectOption('#arm',String(j));await ready();
    await page.click('#zero');await ready();
    assert.match(await page.textContent('#clock'),/Inicio de la retirada/);
    assert.equal(await page.locator('.cross:visible').count(),0);
    assert.equal(await page.evaluate(()=>Math.abs(videos[1].currentTime-videos[0].currentTime)<.012),true);
   }
   await page.click('#play');await page.waitForFunction(()=>videos[0].currentTime>scene.start+.16);
   await page.click('#play');await ready();
   await page.click('#end');await ready();
   assert.match(await page.textContent('#clock'),/10,00 s/);
   await page.click('#start');await ready();
   assert.equal(await page.evaluate(()=>videos.every(v=>v.currentTime===0&&v.paused)),true);
  }
  for(const sel of ['scale','channel','feature','group']){
    const n=await page.locator('#'+sel+' option').count();
    for(let i=0;i<n;i++){
     await page.selectOption('#'+sel,{index:i});
     assert.equal(await page.locator('#rows tr').count(),4);
     assert.doesNotMatch(await page.locator('main').innerText(),/NaN|undefined|Infinity/);
     assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
    }
  }
  for(const op of ['failure','bare','glove'])for(const phase of ['0','1']){
   await page.selectOption('#cover',op);
   await page.selectOption('#phase2',phase);
   await page.waitForFunction(()=>document.images.length===3&&[...document.images].every(im=>im.complete&&im.naturalWidth>0));
   assert.equal(await page.locator('#shadowRows tr').count(),3);
   assert.equal(await page.evaluate(()=>[...document.querySelectorAll('.table')].every(v=>v.scrollWidth===v.clientWidth)),true);
   assert.equal(await page.evaluate(()=>[...document.querySelectorAll('td:not(:first-child)')].every(v=>Boolean(v.dataset.title))),true);
   if(op==='failure'&&phase==='0')await page.locator('#shadowPanel').screenshot({path:process.env.B+'/sombra'+width+'.png'});
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
  }
  assert.deepEqual(errors,[]);
  console.log('Ancho',width,'· 15 combinaciones de video, reproducción y controles sin errores');
  await page.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
