const {chromium}=require('playwright-core'),path=require('node:path'),assert=require('node:assert/strict'),url=require('node:url');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [375,1120]){
 const p=await b.newPage({viewport:{width,height:1024},offline:true}),errors=[];
 p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
 const valid=()=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!/NaN|undefined|Infinity/.test(document.body.innerText));
 for(const k of ['principal','deriva','estres','base','alto','t0','t1','t2','t3','transferencia','lognormal','gompertz','regresion','historico','total']){
   await p.selectOption('#bank',k);assert.equal(await p.locator('#table tr').count(),6);assert(await valid());
 }
 for(const k of ['total','base','alto','transferencia','lognormal','gompertz','estres']){
   await p.selectOption('#stage',k);assert.equal(await p.locator('#arms tr').count(),6);assert(await valid());
 }
 await p.click('#prev');await p.click('#prev');assert.equal(await p.locator('#pair').innerText(),'48 / 48');
 await p.click('#next');assert.equal(await p.locator('#pair').innerText(),'1 / 48');
 for(const k of ['prefix','red'])for(const m of ['1','0']){
   await p.click('#'+k);await p.selectOption('#law',m);
   assert(await p.evaluate(([id,n])=>{
     for(let i=0;i<48;i++){
       const el=document.getElementById('slider');el.value=i;el.dispatchEvent(new Event('input'));
       const j=4*i+2*n;
       if(document.querySelectorAll('#chart polyline').length!==data.rows.slice(j,j+2).filter(r=>r.c[id]).length)return false;
       if(!document.getElementById('info').innerText.includes(fmt(data.rows[j].T)))return false;
     }
     return true;
   },[k,m]));assert(await valid());
 }
 await p.click('#next');await p.click('#next');assert.equal(await p.locator('#chart polyline').count(),2);
 assert.deepEqual(errors,[]);if(process.env.SHOTS)await p.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true});
 console.log(width,'15 escenarios, 7 análisis y 96 parejas en ambos modos');await p.close();
}
}finally{await b.close()}})();
