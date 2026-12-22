const {chromium} = require("playwright-core");
const assert = require("node:assert/strict");
const path = require("node:path");
const {pathToFileURL} = require("node:url");

(async () => {
  const browser = await chromium.launch({channel:"chrome", headless:true,
    args:["--disable-background-networking", "--disable-sync"]});
  try {
    const page = await browser.newPage({offline:true, viewport:{width:1180,height:820}});
    const errors = [];
    page.on("pageerror", err => errors.push(err.message));
    // Reloj de prueba controlado. El navegador sigue ejecutando el sitio y la descarga.
    await page.addInitScript(() => {
      const queue = new Map();
      let now=0, id=0;
      window.requestAnimationFrame = f => { queue.set(++id,f);return id; };
      window.cancelAnimationFrame = i => queue.delete(i);
      window.paso = dt => {
        now+=dt;
        const callbacks = [...queue.values()];
        queue.clear();
        callbacks.forEach(f=>f(now));
      };
    });
    await page.goto(pathToFileURL(path.resolve(__dirname,"Baliza268.html")).href);
    const click = id => page.evaluate(x=>document.getElementById(x).click(),id);
    const geometry = await page.evaluate(()=>{
      const target = document.querySelector("#target").getBoundingClientRect();
      const boxes = [...document.querySelectorAll("#target i")].map(x=>x.getBoundingClientRect());
      return {count:boxes.length, ratio:target.width/target.height,
        x:(boxes[0].x+boxes[0].width/2-target.x)/target.width,
        y:(boxes[0].y+boxes[0].height/2-target.y)/target.height};
    });
    assert.equal(geometry.count,8);
    assert(Math.abs(geometry.ratio-9/16)<.001 && Math.abs(geometry.x-.18)<.001 && Math.abs(geometry.y-.5)<.001);
    await click("start");
    await page.evaluate(()=>{paso(16);paso(140)});
    assert.equal(await page.locator("#save").isVisible(),false);
    await click("start"); await click("cancel");
    assert.equal(await page.locator("#save").isVisible(),false);
    await click("start");
    const pulses = await page.evaluate(()=>{
      let prev=false, n=0;
      for(let i=0;i<1000;i++){
        paso(1000/60);
        const lit = document.querySelector("#mark").classList.contains("active");
        if (lit && !prev) n++;
        prev=lit;
      }
      return n;
    });
    assert.equal(pulses,7);
    const pending = page.waitForEvent("download",{timeout:5000});
    await click("save");
    const file = await pending;
    const chunks=[];
    for await(const data of await file.createReadStream()) chunks.push(data);
    const ref = JSON.parse(Buffer.concat(chunks));
    assert.equal(ref.schema,"capilar-clock-268");
    assert.equal(ref.origin,"display");
    assert.equal(ref.calibrated,false);
    assert.equal(ref.pulseUS.length,7);
    assert.equal(ref.frames.length,0);
    const gaps = ref.pulseUS.slice(1).map((t,i)=>t-ref.pulseUS[i]);
    assert(Math.min(...gaps)>=450000 && Math.max(...gaps)-Math.min(...gaps)>=180000);
    if (process.argv[2]) {
      await page.screenshot({path:path.join(process.argv[2],"pantalla.png")});
      require("node:fs").writeFileSync(path.join(process.argv[2],"pantalla.json"),JSON.stringify(ref));
    }
    await page.setViewportSize({width:375,height:740});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=375));
    assert.deepEqual(errors,[]);
    console.log("Geometría, cancelación, interrupción, siete pulsos, descarga y ancho móvil correctos.");
  } finally { await browser.close(); }
})().catch(err=>{console.error(err);process.exitCode=1});
