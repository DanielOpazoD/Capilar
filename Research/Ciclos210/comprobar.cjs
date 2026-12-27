const {chromium}=require('playwright-core'),path=require('node:path'),assert=require('node:assert/strict'),url=require('node:url');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [375,1120]){
 const p=await b.newPage({viewport:{width,height:1024},offline:true}),errors=[];
 p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
 const valid=()=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!/NaN|undefined|Infinity/.test(document.body.innerText));
 for(const [id,row,n] of [['bank','#table tr',6],['stage','#arms tr',5],['wait','#limits b',3],['sample','#times tr',2]]){
   const selected=await p.locator('#'+id).inputValue();
   for(const k of await p.locator('#'+id+' option').evaluateAll(v=>v.map(x=>x.value))){
     await p.selectOption('#'+id,k);assert.equal(await p.locator(row).count(),n);assert(await valid());
   }
   await p.selectOption('#'+id,selected);
 }
 await p.click('#prev');assert.equal(await p.locator('#pair').innerText(),'64 / 64');
 await p.click('#next');assert.equal(await p.locator('#pair').innerText(),'1 / 64');
 for(const k of ['prob','color'])for(const c of ['fuerte','fina','frontera'])for(const m of ['1','2','3']){
   await p.click('#'+k);await p.selectOption('#codec',c);await p.selectOption('#law',m);
   assert(await p.evaluate(([id,c,n])=>{
     for(let i=0;i<64;i++){
       const el=document.getElementById('slider');el.value=i;el.dispatchEvent(new Event('input'));
       const j=4*i;
       if(document.querySelectorAll('#chart polyline').length!==[data.pictures[c][j],data.pictures[c][j+(+n)]].filter(r=>r.q[id]).length)return false;
       if(!document.getElementById('date').innerText.includes(fmt(data.pictures[c][j].T)))return false;
       if(!pixels[frames[c][j].id]||!pixels[frames[c][j+(+n)].id])return false;
     }
     return true;
   },[k,c,m]));assert(await valid());
 }
 await p.click('#next');
 await p.evaluate(()=>Promise.all([...document.images].map(v=>v.decode())));
 assert.deepEqual(errors,[]);if(process.env.SHOTS)await p.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true});
 console.log(width,'17 escenarios, 9 análisis, 3 muestras por cierres y 576 parejas en ambos modos');await p.close();
}
}finally{await b.close()}})();
