const {chromium}=require('playwright-core'),path=require('node:path'),assert=require('node:assert/strict'),url=require('node:url');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [375,1120]){
 const p=await b.newPage({viewport:{width,height:1024},offline:true}),errors=[];
 p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
 const valid=()=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!/NaN|undefined|Infinity/.test(document.body.innerText));
 for(const k of ['principal','deriva','estres','base','alto','t0','t1','t2','t3','frontera','p85','p885','p898','regresion','historico','total']){
   await p.selectOption('#bank',k);assert.equal(await p.locator('#table tr').count(),6);assert(await valid());
 }
 for(const k of ['total','base','alto','frontera','estres']){
   await p.selectOption('#stage',k);assert.equal(await p.locator('#arms tr').count(),5);assert(await valid());
 }
 for(const i of [0,1,2,4,5,6,3]){
   await p.selectOption('#wait',String(i));assert.equal(await p.locator('.metric').count(),4);assert.equal(await p.locator('#coding tr').count(),3);assert(await valid());
 }
 await p.click('#prev');await p.click('#prev');assert.equal(await p.locator('#pair').innerText(),'64 / 64');
 await p.click('#next');assert.equal(await p.locator('#pair').innerText(),'1 / 64');
 for(const k of ['prefix','red'])for(const m of ['1','2','3']){
   await p.click('#'+k);await p.selectOption('#law',m);
   assert(await p.evaluate(([id,n])=>{
     for(let i=0;i<64;i++){
       const el=document.getElementById('slider');el.value=i;el.dispatchEvent(new Event('input'));
       const j=4*i;
       if(document.querySelectorAll('#chart polyline').length!==[data.rows[j],data.rows[j+(+n)]].filter(r=>r.c[id]).length)return false;
       if(!document.getElementById('info').innerText.includes(fmt(data.rows[j].T)))return false;
     }
     return true;
   },[k,m]));assert(await valid());
 }
 await p.click('#next');await p.click('#next');assert(await valid());
 assert.deepEqual(errors,[]);if(process.env.SHOTS)await p.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true});
 console.log(width,'16 escenarios, 5 análisis y 192 parejas en ambos modos');await p.close();
}
}finally{await b.close()}})();
