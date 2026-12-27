const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const path=require("node:path");
const os=require("node:os");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true});
 try{
  for(const width of [1200,390]){
   const pg=await browser.newPage({viewport:{width,height:980}});
   let errors=[];
   pg.on('pageerror',e=>errors.push(e.message));
   pg.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Red')});
   await pg.goto(pathToFileURL(path.resolve("Limite394.html")).href,{timeout:120000});
   await pg.waitForFunction(()=>document.body.dataset.test==="28,19,0");
   await pg.locator('#weak').click({timeout:60000});
   await pg.waitForFunction(()=>document.body.dataset.test.startsWith("18,19,"));
   assert.ok(await pg.evaluate(()=>+document.body.dataset.test.split(',')[2]>0));
   await pg.screenshot({path:path.join(process.env.SCREENSHOTS||os.tmpdir(),'limite394-'+width+'.png'),fullPage:true,timeout:90000});
   const n=await pg.evaluate(async()=>{
    let cnt=0;
    for(let level of [18,28]){
      crf=level;
      for(let i=0;i<20;i++){
        $('time').value=i;
        await draw();
        if(crf===28&&document.body.dataset.test!=='28,'+i+',0')throw Error('Cuadro distinto');
        if(document.body.scrollWidth>innerWidth)throw Error('Desborde');
        if(/NaN|undefined/.test(document.body.innerText))throw Error('Cifra inválida');
        cnt++;
      }
    }
    return cnt;
   });
   assert.deepEqual(errors,[]);
   console.log(width,n);
   await pg.close();
  }
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
