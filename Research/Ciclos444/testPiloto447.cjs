const { chromium } = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const { pathToFileURL } = require("node:url");
const assert = require("node:assert/strict");
const folder =
  process.env.SCREENSHOTS ||
  fs.mkdtempSync(path.join(os.tmpdir(), "piloto447-"));
(async () => {
  console.log(folder);
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const page = await browser.newPage({
      acceptDownloads: true,
      viewport: { width: 1200, height: 840 },
    });
    page.setDefaultTimeout(6000);
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));
    page.on("console", (e) => {
      if (e.type() === "error") errors.push(e.text().slice(0, 120));
    });
    page.on("request", (r) => {
      if (!/^(file|blob|data):/.test(r.url()))
        errors.push(r.url().slice(0, 60));
    });
    await page.goto(
      pathToFileURL(path.resolve(process.argv[2] || "Piloto447.html")).href,
    );
    const shot = async (tag, width, height) => {
      await page.setViewportSize({ width, height });
      assert.equal(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        true,
      );
      await page.screenshot({
        path: path.join(folder, tag + width + ".png"),
        fullPage: true,
      });
    };
    const play = async () => {
      await page.click("#play");
      await page.waitForFunction(
        () =>
          !document.querySelector("video").paused &&
          document.querySelector("video").currentTime > 0.1,
      );
      assert.equal(await page.isVisible("#reply"), false);
    };
    const tick = async () => {
      await page.click("#tick");
      await page.waitForFunction(
        () => document.querySelector("#digits").textContent !== "0,00 s",
      );
      await page.click("#tick");
      assert.equal(await page.isDisabled("#tick"), true);
    };
    // Adelanto exclusivo del test después de comprobar reproducción real.
    const end = async () => {
      await page.evaluate(() => {
        const v = document.querySelector("video");
        v.currentTime = v.duration - 0.09;
      });
      await page.waitForSelector("#reply");
    };
    await page.waitForFunction(
      () => document.querySelector("video").readyState >= 2,
    );
    await shot("inicio", 1200, 840);
    await page.check("#mode");
    await shot("inicio", 390, 844);
    await shot("inicio", 320, 640);
    await page.uncheck("#mode");
    for (let i = 0; i < 20; i++) {
      if (i === 14) {
        await page.waitForSelector("#rest");
        assert.equal(await page.isVisible("#results"), false);
        await page.click("#next");
      }
      assert.equal(await page.isVisible("#results"), false);
      assert.equal(await page.locator("#body tr").count(), 0);
      assert.equal(
        await page.textContent("#block"),
        i < 14 ? "Serie A" : "Serie B",
      );
      if (i === 1) await page.check("#mode");
      if (i === 2) await page.uncheck("#mode");
      if (i === 3) await page.setViewportSize({ width: 1200, height: 840 });
      await play();
      if (i === 1) {
        await tick();
        await end();
        await play();
        await tick();
      }
      await end();
      if (i === 0) {
        await page.fill("#seconds", "-1");
        await page.click("#save");
        assert.equal(await page.isVisible("#error"), true);
      }
      if (i === 1) await shot("cronometro", 390, 844);
      if (i < 2 || i % 4 === 0) {
        await page.fill("#seconds", "3,25");
        await page.click("#save");
      } else await page.click(["", "#absent", "#no", "#unsure"][i % 4]);
    }
    await page.waitForSelector("#results");
    assert.equal(await page.locator("#body tr").count(), 20);
    await shot("final", 1200, 840);
    await shot("final", 390, 844);
    await page.locator("#cut").press("Home");
    assert.match(await page.textContent("#score"), /2 de los 2/);
    await page.locator("#cut").press("End");
    assert.match(await page.textContent("#score"), /0 de los 2/);
    await page.click("#restore");
    const [download] = await Promise.all([
      page.waitForEvent("download"),
      page.click("#export"),
    ]);
    const csv = fs.readFileSync(await download.path(), "utf8");
    const rows = csv
      .trim()
      .split(/\r?\n/)
      .map((line) => line.split(";"));
    assert.equal(rows.length, 21);
    const cols = rows.shift();
    assert.equal(cols.length, 94);
    assert.ok(rows.every((r) => r.length === cols.length));
    assert.equal(new Set(rows.map((r) => r[1])).size, 18);
    const primary = rows.filter((r) => r[13] === "principal");
    assert.equal(primary.length, 12);
    assert.equal(primary.filter((r) => r[14] === "llega").length, 8);
    for (const kind of ["detenida", "nula"])
      assert.equal(primary.filter((r) => r[14] === kind).length, 2);
    for (let i = 0; i < 20; i++) {
      const row = rows[i];
      assert.equal(row[5], row[cols.indexOf("cruce_90_0_s")]);
      if (i >= 14) assert.equal(row[13], "vecino");
      if (!row[16]) continue;
      const base = rows[Number(row[16]) - 1];
      assert.equal(row[15], base[15]);
      assert.equal(base[13], "principal");
      assert.equal(base[5], row[5]);
      if (i < 14) {
        assert.equal(base[1], row[1]);
        assert.ok(i + 1 - Number(row[16]) >= 5);
      } else assert.notEqual(base[1], row[1]);
    }
    const second = rows[1];
    assert.equal(second[2], "visible");
    assert.equal(second[4], "3,25");
    assert.equal(second[11], "2");
    const attempts = JSON.parse(second[22].slice(1, -1).replaceAll('""', '"'));
    assert.equal(attempts.length, 2);
    assert.ok(
      attempts.every((a) => a.first > 0 && a.last > a.first && a.complete),
    );
    assert.ok(
      Math.abs(attempts[1].last - Number(second[10].replace(",", "."))) < 1e-6,
    );
    assert.ok(Number(second[21].replace(",", ".")) > 0);
    assert.ok(rows.every((r) => r[9] === "" || r === second));
    await page.click("#reset");
    await page.click("#cancel");
    await page.waitForSelector("#results");
    await page.click("#reset");
    await page.click("#again");
    await page.waitForSelector("#trial");
    assert.equal(await page.locator("#body tr").count(), 0);
    assert.equal(await page.isChecked("#mode"), false);
    assert.deepEqual(errors, []);
    console.log(
      "20 presentaciones, 3 anchos, 2 modos, 4 respuestas, pausas entre series, 71 cortes, CSV y reinicio verificados.",
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
