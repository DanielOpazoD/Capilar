const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const path = require("node:path");
(async () => {
  const b = await chromium.launch({ channel: "chrome", headless: true });
  try {
    for (const width of [390, 1250]) {
      const page = await b.newPage({ viewport: { width, height: 940 } });
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      page.on("console", (e) => {
        if (e.type() === "error") errors.push(e.text().slice(0, 120));
      });
      page.on("request", (r) => {
        if (!/^(file|data):/.test(r.url())) errors.push("salida externa");
      });
      await page.goto(
        pathToFileURL(path.join(process.cwd(), "Capilar358.html")).href,
      );
      async function check() {
        assert.deepEqual(errors, []);
        const a = await page.evaluate(() => [
          document.body.scrollWidth,
          innerWidth,
          /(NaN|undefined|Infinity)/.test(document.body.innerText),
        ]);
        assert(a[0] <= a[1], a.join(" "));
        assert(!a[2]);
      }
      await check();
      await page.screenshot({
        path: path.join(
          require("node:os").tmpdir(),
          "capilar358-" + width === 390 ? "movil.png" : "pc.png",
        ),
      });
      const counts = await page.evaluate(() => {
        let n = 0,
          plots = 0;
        for (const opt of $("stage").options) {
          $("stage").value = opt.value;
          for (const k of ["mezcla", "principal", "revision"]) {
            mode = k;
            show();
            n++;
            if (
              !$("cards").textContent.includes(
                frac(
                  G["lentos_" + opt.value][k].joint,
                  G["lentos_" + opt.value][k].n,
                ),
              )
            )
              throw Error("conteo");
            if (/NaN|undefined|Infinity/.test($("result").innerText))
              throw Error("texto");
          }
        }
        for (const opt of $("wave").options) {
          $("wave").value = opt.value;
          model();
          if (/NaN|undefined|Infinity/.test($("reason").innerHTML))
            throw Error("óptica");
        }
        for (const h of Object.keys(hands).slice(
          0,
          innerWidth < 500 ? 4 : 100,
        )) {
          $("hand").value = h;
          for (let j = 0; j < 4; j++)
            for (const signal of ["observed", "pred"]) {
              $("slot").value = j;
              $("t").value = plots % 38;
              $("signal").value = signal;
              plot();
              plots++;
              if (/NaN|undefined|Infinity/.test($("pairs").innerHTML))
                throw Error("curvas " + h + " " + j);
            }
        }
        return { n, plots };
      });
      await page.locator("[data-m=principal]").click();
      await check();
      await page.locator("[data-view=pairs]").click();
      await page.selectOption("#hand", "28406014");
      await page.selectOption("#slot", "2");
      for (const s of ["1", "0", "2"]) {
        await page.locator("[data-example='" + s + "']").click();
        assert.equal(await page.inputValue("#slot"), s);
        assert.ok(await page.isVisible("#example"));
        await check();
      }

      await page.selectOption("#signal", "pred");
      await page.locator("#t").press("End");
      await check();
      assert.equal(await page.innerText("#time"), "9,75 s");
      if (width > 500)
        await page.screenshot({
          path: path.join(
            require("node:os").tmpdir(),
            "capilar358-" + "pares.png",
          ),
          fullPage: true,
        });
      await page.locator("[data-view=reason]").click();
      await page.selectOption("#wave", "nuevo");
      await check();
      await page.locator("[data-view=result]").click();
      await check();
      console.log({ width, ...counts, errors });
      await page.close();
    }
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
