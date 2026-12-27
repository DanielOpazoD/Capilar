const {chromium}=require('playwright-core'),path=require('node:path'),assert=require('node:assert/strict'),url=require('node:url');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [375,1120]){
const p=await b.newPage({viewport:{width,height:950},offline:true}),errors=[];
p.on('pageerror',e=>errors.push(String(e)));
await p.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
for(const k of ['principal','deriva','estres','base','alto','total']){
await p.selectOption('#scenario',k);
assert.equal(await p.locator('#table tr').count(),9);
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!/NaN|undefined|Infinity/.test(document.body.innerText)))}
for(const k of ['178','184']){await p.selectOption('#version',k);assert.equal(await p.locator('.pair').count(),48)}
for(const k of ['alto','base']){await p.selectOption('#level',k);assert.equal(await p.locator('.bins').count(),10);assert((await p.locator('#explain').innerText()).includes(k==='base'?'176':'189'));assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))}
assert.deepEqual(errors,[]);if(process.env.SHOTS)await p.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true});
console.log(width,'seis grupos y dos lecturas de 48 pares sin conexión');await p.close();}
}finally{await b.close()}})();
