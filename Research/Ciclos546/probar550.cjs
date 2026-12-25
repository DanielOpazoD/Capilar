/* Prueba automatizada del visor local. No requiere datos externos. */
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
const assert = require("node:assert/strict");
(async () => {
 const browser=await chromium.launch({headless:true});
 try{
  const errors=[], page=await browser.newPage();
  page.on("pageerror",error=>errors.push(String(error)));
  page.on("request",r=>{if(r.url().startsWith("http")) errors.push("Solicitud externa")});
  await page.goto(pathToFileURL(path.resolve("Capilar550.html")).href);
  for (const width of [1180,390,320]){
   await page.setViewportSize({width,height:930});
   for(const key of ["centro","borde","derecha","izquierda"]){
    await page.selectOption("#pattern",key);
    assert.equal(await page.locator(".screen canvas").count(),4);
    await page.waitForFunction(()=>Array.from(document.querySelectorAll("canvas")).every(c=>c.getContext("2d").getImageData(42,42,1,1).data[3]>0));
    const state=await page.evaluate(()=>[document.body.scrollWidth,document.documentElement.clientWidth]);
    assert(state[0]<=state[1]+1,state.join(","));
   }
   for(const val of ["oc","bl","w","d"])await page.selectOption("#view",val);
   for(const group of ["replica","ondas","examen"]){
    await page.click('[data-bank="'+group+'"]');
    assert.equal(await page.locator("tbody tr").count(),3)
   }
   await page.click("#zoom");
   assert.equal(await page.getAttribute("#zoom","aria-pressed"),"true");
   await page.click("#zoom");
   await page.focus("#time");
   await page.keyboard.press("Home");
   assert.equal(await page.textContent("#t"),"0,60 s");
   await page.click("#next");
   await page.click("#prev");
   await page.click("#play");
   await page.waitForFunction(()=>Number(document.querySelector("#time").value)>0);
   await page.click("#play");
   await page.focus("#time");await page.keyboard.press("End");
   await page.selectOption("#pattern","centro");
   await page.click("#zoom");
   if(process.env.Z)await page.screenshot({path:path.join(process.env.Z,'visor'+width+'.jpg'),type:'jpeg',fullPage:true}); await page.click("#zoom");
  }
  assert.deepEqual(errors,[]);
  console.log("OK · 3 anchos, 4 direcciones, 4 mapas y 3 bancos, controles de reproducción y cero consultas externas");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
