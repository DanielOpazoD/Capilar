const {chromium}=require("playwright-core"),assert=require("node:assert/strict");
(async()=>{
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{
const p=await b.newPage();let errors=[],n=0;
p.on('pageerror',e=>errors.push(e.message))
await p.goto('file://'+process.cwd()+'/Panel.html')
for(const width of [320,1080]){
await p.setViewportSize({width,height:960});
await p.screenshot({path:require('os').tmpdir()+'/capilar80-'+width+'.png'})
await p.locator("#long").click();assert.equal(await p.locator("#late tbody tr").count(),4);assert.ok(await p.locator("#late").isVisible());await p.locator("#global").click();assert.ok(await p.locator("#general").isVisible());
for(const g of ['','examen','replica']){
await p.selectOption('#bank',g)
for (const s of ['all','0','3','6','8','slow']){
await p.locator('[data-range="'+s+'"]').click()
assert.equal(await p.locator('#compare tr').count(),3)
assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth))
n++
}}
for(const v of ['0','4']){
await p.selectOption('#variant',v)
for(const i of [13,37,61,127]){
await p.locator('#density button').getByText(String(i),{exact:true}).click()
assert.equal(await p.locator('#atlas circle').count(),i)
n++
}}
await p.locator('#jump').click()
await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>v.readyState>=2))
await p.locator('#seek').focus()
await p.keyboard.press('Home')
await p.locator('#play').click()
await p.waitForFunction(()=>Array.from(document.querySelectorAll('video')).every(v=>!v.paused))
await p.waitForTimeout(550)
await p.locator('#play').click()
const [a,c]=await p.evaluate(()=>Array.from(document.querySelectorAll('video')).map(v=>v.currentTime))
assert.ok(Math.abs(a-c)<.12)
await p.selectOption('#bank','');await p.locator('[data-range="all"]').click()
}
assert.deepEqual(errors,[])
console.log(n,'comprobaciones y reproducción correctas')
} finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
