const {chromium}=require('playwright-core');
const {pathToFileURL}=require('url');
const {strict:assert}=require('assert');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CAPILAR_CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 try{
 for(const width of [1160,390]){
 const page=await browser.newPage({viewport:{width,height:890}});
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Solicitud externa')});
 await page.goto(pathToFileURL(process.argv[2]).href);
 const cases=await page.locator('#case option').count();
 assert.equal(cases,process.argv[3]?2:3);
 for(let i=0;i<cases;i++){
  await page.selectOption('#case',String(i));
  await page.waitForFunction(()=>[...document.querySelectorAll('video')].every(v=>v.readyState>=2&&v.videoWidth>0));
  await page.click('#zero');
  await page.waitForFunction(()=>[...document.querySelectorAll('video')].every(v=>!v.seeking&&v.currentTime>3));
  assert.match(await page.textContent('#clock'),/Retirada/);
  await page.click('#play');
  await page.waitForFunction(()=>document.querySelector('video').currentTime>current.start+.25);
  await page.click('#play');
  await page.click('#rest');
  await page.waitForFunction(()=>[...document.querySelectorAll('video')].every(v=>!v.seeking&&v.paused&&v.currentTime===0));
 }
 await page.selectOption('#case','0');
 await page.selectOption('#width','12');
 await page.selectOption('#width','18');
 assert.match(await page.textContent('#bars'),/30 \/ 37/);
 const sets=await page.locator('#group option').count();
 assert.equal(sets,process.argv[3]?1:3);
 for(let i=0;i<sets;i++){
  await page.selectOption('#group',{index:i});
  assert.equal(await page.locator('#results tr').count(),3);
 }
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
 await page.evaluate(()=>window.scrollTo(0,0));
 await page.screenshot({path:process.env.B+'/informe'+width+'.png'});
 console.log(width,cases,errors);
 assert.deepEqual(errors,[]);
 await page.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
