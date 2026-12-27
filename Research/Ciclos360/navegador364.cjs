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
        pathToFileURL(path.join(process.cwd(), "Capilar364.html")).href,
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
      const pic = (key, fullPage = false) =>
        page.screenshot({
          path: path.join(
            process.env.SCREENSHOTS || require("node:os").tmpdir(),
            "capilar364-" + width + "-" + key + ".png",
          ),
          fullPage,
        });
      await pic("summary");
      const stages = await page.evaluate(() => {
        let n = 0;
        for (const opt of $("bank").options) {
          $("bank").value = opt.value;
          show();
          const m = G[opt.value].slow.principal;
          if (
            !$("cards").textContent.includes(frac(m.joint, m.n)) ||
            /NaN|undefined|Infinity/.test($("summary").innerText)
          )
            throw Error(opt.value);
          n++;
        }
        return n;
      });
      await page.selectOption("#bank", "Nuevo");
      await check();
      await page.locator("[data-tab=cases]").click();
      await check();
      const profiles = await page.evaluate(() => {
        let count = 0;
        for (const f of $("filter").options) {
          $("filter").value = f.value;
          fill();
          for (const opt of Array.from($("item").options).slice(
            0,
            innerWidth < 500 ? 6 : 1700,
          )) {
            $("item").value = opt.value;
            $("step").value = count % 38;
            plot();
            count++;
            if (/NaN|undefined|Infinity/.test($("cases").innerHTML))
              throw Error(f.value + " " + opt.value);
          }
        }
        return count;
      });
      await page.selectOption("#filter", "side");
      await page.locator("#next").click();
      await check();
      await page.locator("#step").press("End");
      assert.equal(await page.innerText("#time"), "9,75 s");
      await page.selectOption("#filter", "new");
      await check();
      await pic("case", true);
      await page.selectOption("#filter", "twins");
      assert.equal(await page.locator("#item option").count(), 342);
      assert(await page.locator("#pair").isVisible());
      await page.locator("#step").press("End");
      assert((await page.innerText("#duoInfo")).includes("9,75 s"));
      assert.equal(await page.locator("#duoTable tbody tr").count(), 2);
      await check();
      await pic("pairs", true);
      await page.locator("[data-tab=physics]").click();
      await check();
      await pic("physics", true);
      await page.locator("[data-tab=summary]").click();
      await check();
      console.log({ width, stages, profiles, errors });
      await page.close();
    }
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
