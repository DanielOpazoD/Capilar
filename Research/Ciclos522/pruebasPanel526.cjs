const { chromium } = require("playwright")
const assert = require("node:assert/strict")
const { pathToFileURL } = require("node:url")
const path = require("node:path")

;(async () => {
  const browser = await chromium.launch({ headless: true })
  try {
    const page = await browser.newPage({ offline: true })
    const errors = []
    page.on("pageerror", (e) => errors.push(e.message))
    page.on("request", (r) => {
      if (!r.url().startsWith("file:")) errors.push(r.url())
    })
    await page.goto(
      pathToFileURL(
        process.argv[2] || path.resolve(__dirname, "Capilar526.html"),
      ).href,
    )
    const sample = await page.locator("#sample").textContent()
    for (const width of [375, 1280]) {
      await page.setViewportSize({ width, height: 940 })
      const check = await page.evaluate(() => {
        let tests = 0
        function verify(id) {
          tests++
          if (
            document.body.scrollWidth > innerWidth + 1 ||
            /undefined|NaN|Infinity/.test(document.body.innerText)
          )
            throw Error("Presentación inválida " + id)
          if (
            el("detail").hidden === !!pool.length ||
            el("blank").hidden !== !!pool.length
          )
            throw Error("Visibilidad " + id)
          if (!pool.length) return
          const r = pool[current]
          if (
            !el("reason").textContent.includes(r.why) ||
            el("cards").children.length !== 4
          )
            throw Error("Toma " + id)
          const paths = el("plot").querySelectorAll("polyline")
          if (
            r.case !== "nula" &&
            (reference[r.hand + "." + r.case].length !== 301 || !paths.length)
          )
            throw Error("Referencia " + id)
          if (/NaN|Infinity/.test(el("plot").innerHTML))
            throw Error("Gráfico " + id)
          for (const [key, values] of [
            ["times", r.points],
            ["weights", r.weights],
          ]) {
            const cells = el(key).children
            if (cells.length !== 25) throw Error("Malla " + key)
            for (const [j, v] of values.entries()) {
              const text =
                v == null ? "—" : key === "times" ? fmt(v) : fmt(v * 100, 1)
              if (cells[j].textContent !== text) throw Error("Celda " + key)
            }
          }
        }
        for (let i = 0; i < rows.length; i++) {
          show(i)
          verify(i)
        }
        for (const band of el("band").options)
          for (const kind of el("kind").options)
            for (const crf of el("crf").options) {
              el("band").value = band.value
              el("kind").value = kind.value
              el("crf").value = crf.value
              refresh()
              verify([band.value, kind.value, crf.value])
            }
        el("reset").click()
        for (const s of el("series").options) {
          el("series").value = s.value
          refresh()
          verify(s.value)
          if (s.value && pool.some((r) => r.set !== s.value))
            throw Error("Serie")
        }
        el("reset").click()
        return tests
      })
      await page.locator("#zoom").check()
      await page.locator("#times .tile").first().click()
      assert.equal(
        await page.locator("#weights .active").getAttribute("data-i"),
        "0",
      )
      await page.locator("#next").click()
      await page.locator("#prev").click()
      await page.locator("#reset").click()
      assert.equal(await page.locator("#sample").textContent(), sample)
      console.log(width, check)
    }
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e)
  process.exit(1)
})
