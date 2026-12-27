// Ejecución sin navegador de la secuencia que usa el lienzo del patrón.
// La pantalla real y su frecuencia efectiva se deben comprobar por separado.
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'
import assert from 'node:assert/strict'

const page = readFileSync(new URL('Patron156.html',import.meta.url),'utf8')
const events = {}, elements = {}
let next, draw
const canvas = {
  fillRect() { draw = [] },
  beginPath() {},
  arc(x,y,r) { draw.push({x,y,r,color:this.fillStyle}) },
  fill() {}
}
function getElementById(id) {
  return elements[id] ??= {
    value: '6', checked: false, hidden: false, textContent:'',
    addEventListener(type,action) { events[id+type] = action },
    getContext() { return canvas }
  }
}
const opt = {
  innerWidth:1170,innerHeight:820,devicePixelRatio:1,
  document: { getElementById, addEventListener(k,f) { events[k] = f } },
  window: { addEventListener(k,f) { events[k] = f } },
  requestAnimationFrame(fn) { next = fn }
}
runInNewContext(page.match(/<script>([\s\S]+?)<\/script>/)[1],opt)

for (const rate of [30,60,120]) {
  for (const choice of ['1','3','6','7','8','static','flash','stop']) {
    events.resetclick()
    elements.duration.value = choice
    elements.motion.checked = true
    events.goclick()
    let origin = null, first = null, last = null, release = null, flat = true, x0
    for (let i=0; i<=15*rate && next; i++) {
      const now = i*1000/rate
      const frame = next
      next = undefined
      frame(now)
      const [ring,disk,cue] = draw
      x0 ??= disk.x
      flat &&= Math.abs(x0-disk.x) < 1
      assert.equal(ring.color,'#171717')
      assert.equal(ring.x,cue.x)
      assert.equal(disk.y,cue.y)
      const [r,g] = disk.color.match(/\d+/g).map(Number)
      if (cue.color === '#ededed') {
        origin ??= now
        release ??= r-g
        if (r-g >= 84) first ??= (now-origin)/1000
        last = r-g
      }
    }
    assert.equal(origin,3500)
    assert.equal(flat,false)
    assert.match(elements.status.textContent,/^Fin/)
    if (choice === 'static') assert.equal(release,92)
    else assert.equal(release,12)
    if (choice === 'stop') assert.equal(first,null)
    else if (choice === 'flash') assert.equal(last,12)
    else if (choice !== 'static') {
      assert.ok(first !== null && Math.abs(first-Number(choice)) < .18)
      console.log('DISPLAY',rate,choice,first)
    }
  }
}
events.resetclick()
events.goclick()
next(0)
next(150)
events.resize()
assert.match(elements.status.textContent,/interrumpida/)
console.log('PASS · 24 secuencias de pantalla y cancelación por cambio de tamaño')
