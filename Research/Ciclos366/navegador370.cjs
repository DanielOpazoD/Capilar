const { chromium }=require("playwright");
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const path=require("node:path");
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true});
 try {
  for(const width of [1250,390]){
   const pg=await browser.newPage({viewport:{width,height:980}});
   const errors=[];
   pg.on("pageerror",e=>errors.push(e.message));
   pg.on("console",e=>{if(e.type()==='error')errors.push(e.text().slice(0,100))});
   pg.on("request",r=>{if(!/^(file|data):/.test(r.url()))errors.push("Conexión externa")});
   await pg.goto(pathToFileURL(path.resolve("Capilar370.html")).href);
   async function check(){
    assert.deepEqual(errors,[]);
    const dims=await pg.evaluate(()=>[document.body.scrollWidth,innerWidth,/NaN|undefined|Infinity/.test(document.body.innerText)]);
    assert(dims[0]<=dims[1]&&!dims[2],dims.join('/'));
   }
   const shot=(tag,fullPage=false)=>pg.screenshot({path:path.join(process.env.SCREENSHOTS||require('node:os').tmpdir(),'capilar370-'+width+'-'+tag+'.png'),fullPage});
   await check();await shot("steps");
   const n=await pg.locator('#round option').count();
   assert.equal(n,process.argv.includes("--preview")?1:2);
   for(const sample of ['Factor','18','28','Estres']){await pg.selectOption("#sample",sample);await check()}
   await pg.locator("[data-tab=duo]").click();
   await pg.locator("#jumpWrong").click();
   assert((await pg.innerText("#identity")).includes("7,37 s"));
   await pg.locator("#jumpSame").click();
   assert((await pg.innerText("#identity")).includes("mismos bytes"));
   await pg.selectOption("#filter","collision");await check();
   await pg.locator("#step").press("Home");
   assert.equal(await pg.innerText("#time"),"6,00 s");
   await pg.locator("#zoom").click();
   await pg.locator("#step").press("End");
   assert.equal(await pg.innerText("#time"),"9,75 s");
   await pg.locator("#zoom").click();
   await pg.selectOption("#filter","long");await check();await shot('pair',true);
   const visits=await pg.evaluate((small)=>{
     let total=0;
     for(const q of $("round").options){
       $("round").value=q.value;
       for(const b of $("bank").options){
        $("bank").value=b.value;change();
        if(!$("stats").textContent.includes(frac(selected().slow[mode()].valid,selected().slow[mode()].n)))throw Error('Indicador');
        if(/NaN|undefined|Infinity/.test($("stats").innerHTML+$("methods").innerHTML))throw Error("Comparación");
        for(const f of $("filter").options){
          $("filter").value=f.value;fill();
          for(const opt of Array.from($("item").options).slice(0,small?2:500)){
            $("item").value=opt.value;$("step").value=22+(total%16);$("method").selectedIndex=total%5;
            plot();total++;
            if(/NaN|undefined|Infinity/.test($("duo").innerHTML))throw Error(opt.value);
          }
        }
       }
     }
     return total;
   },width<500);
   await pg.locator("#next").click();await check();
   await pg.locator("[data-tab=results]").click();
   await pg.selectOption("#bank","principal");
   if(n===2) {
    assert((await pg.innerText("#bottleneck")).includes("10 de 56"));
    assert((await pg.innerText("#bottleneck")).includes("quedan 0."));
   }
   await check();await shot("results",true);
   await pg.locator("[data-tab=steps]").click();await pg.locator("details").first().locator("summary").click();await check();
   console.log({width,n,visits,errors});await pg.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
