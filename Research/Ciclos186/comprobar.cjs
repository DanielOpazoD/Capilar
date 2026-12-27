const {chromium}=require('playwright-core'),path=require('node:path'),assert=require('node:assert/strict'),url=require('node:url');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [375,1120]){
const p=await b.newPage({viewport:{width,height:960},offline:true}),errors=[];
p.on('pageerror',e=>errors.push(String(e)));
await p.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
for(const k of ['principal','deriva','estres','base','alto','sinPiloto','total']){
await p.selectOption('#bank',k);
assert.equal(await p.locator('#table tr').count(),4);
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!/NaN|undefined|Infinity/.test(document.body.innerText)))}
for(const k of ['normal','high','inverted','yes','all']){
await p.selectOption('#subset',k);
await p.click('#negative');await p.click('#next');
if(!(await p.locator('#pair').innerText()).startsWith('0 /')){
assert.equal(await p.locator('#chart polyline').count(),2);
assert((await p.locator('#info').innerText()).includes('Sin cruce'))}
await p.click('#prev');await p.click('#positive');
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&!/NaN|undefined|Infinity/.test(document.body.innerText)))}
assert.equal(await p.locator('#arms tr').count(),6);
for(const k of ['red','178','182','190']){await p.selectOption('#version',k);assert.equal(await p.locator('.biasrow i').count(),8);assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))}
assert.deepEqual(errors,[]);if(process.env.SHOTS)await p.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true});
console.log(width,'siete grupos, cinco filtros y dos curvas sin conexión');await p.close();}
}finally{await b.close()}})();
