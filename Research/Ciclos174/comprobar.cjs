const {chromium}=require("playwright-core");
const assert=require("node:assert/strict"),url=require("node:url"),path=require("node:path");
(async()=>{let browser=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [375,1120]){
const p=await browser.newPage({viewport:{width,height:950},offline:true});
const errors=[]; p.on('pageerror',e=>errors.push(String(e)));
await p.goto(url.pathToFileURL(path.resolve(process.argv[2]||'Panel.html')).href);
const n=await p.locator('#demo option').count();assert(n>=2)
for(let k=0;k<n;k++){
await p.selectOption('#demo',String(k));
const good=await p.evaluate(()=>{for(let i=0;i<38;i++){const t=document.getElementById('t');t.value=i;t.dispatchEvent(new Event('input'));if(/NaN|undefined|Infinity/.test(document.body.innerText)||document.querySelectorAll('#track polyline').length!==1)return false;}return true})
assert(good);}
for(const bank of ['estres','deriva','173','total']){await p.selectOption('#bank',bank);assert.equal(await p.locator('tbody#table tr').count(),5)}
await p.selectOption('#demo','0');await p.locator('#t').fill('20');await p.click('#plus');assert.equal(await p.inputValue('#t'),'21')
await p.click('#prev');assert.equal(await p.inputValue('#t'),'20')
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));assert.deepEqual(errors,[]);
if(process.env.SHOTS)await p.screenshot({path:process.env.SHOTS+'/'+width+'.png',fullPage:true})
console.log(width,n*38,'ventanas, cuatro tablas sin red');await p.close()
}
}finally{await browser.close()}})()
