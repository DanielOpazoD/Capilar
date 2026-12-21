const {chromium}=require('playwright-core'),path=require('node:path'),assert=require('node:assert/strict'),url=require('node:url');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [375,1120]){
 const p=await b.newPage({viewport:{width,height:960},offline:true}),errors=[];
 p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
 const valid=()=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!/NaN|undefined|Infinity/.test(document.body.innerText));
 for(const k of ['principal','deriva','estres','base','alto','t0','t1','t2','t3','transferencia','hill','gamma','regresion','total']){
   await p.selectOption('#bank',k); assert.equal(await p.locator('#table tr').count(),6);assert(await valid());
 }
 for(const k of ['estrecho','amplio','estrechoCoste','amplioCoste','mezcla']){
   await p.selectOption('#arm',k);assert.equal(await p.locator('.biasrow i').count(),8);assert(await valid());
 }
 await p.click('#prev');assert.equal(await p.locator('#pair').innerText(),'48 / 48');
 await p.click('#next');assert.equal(await p.locator('#pair').innerText(),'1 / 48');
 for(const k of ['no','yes']){
   await p.click('#'+k);
   assert(await p.evaluate(mode=>{
     for(let i=0;i<48;i++){
       const el=document.getElementById('slider');el.value=i;el.dispatchEvent(new Event('input'));
       if(document.querySelector('#info').innerText.includes('Sin cruce')!==(mode==='no')||
          document.querySelectorAll('#chart polyline').length!==data.pairs[i].filter(r=>r.y&&(r.T===null)===(mode==='no')).length)return false;
     }
     return true;
   },k));assert(await valid());
 }
 await p.click('#next');
 assert.deepEqual(errors,[]);if(process.env.SHOTS)await p.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true});
 console.log(width,'14 grupos, 5 alternativas y 96 pares sin conexión');await p.close();
}
}finally{await b.close()}})();
