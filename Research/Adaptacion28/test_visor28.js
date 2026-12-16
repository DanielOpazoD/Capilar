const fs = require('node:fs')
const assert = require('node:assert/strict')
const vm = require('node:vm')
const html = fs.readFileSync(process.argv[2], 'utf8')
const raw = html.split('id="dataset">')[1].split('</script>')[0]
const elements = {}
function el(id) {
  if (!elements[id]) elements[id] = {id, style: {}, value: '', currentTime: 0, paused: true,
    pause() { this.paused=true }, async play(){ this.paused=false }, setAttribute(k,v){ this[k]=v }}
  return elements[id]
}
el('dataset').textContent = raw
const tabs = ['total','withFlash','withoutFlash'].map(set=>Object.assign(el(set),{dataset:{set}}))
const env = {document:{getElementById:el,querySelectorAll:()=>tabs},requestAnimationFrame:()=>{},assert}
const program = html.split('<script>')[1].split('</script>')[0]
vm.runInNewContext(program+`
assert.equal(data.cases.length,180)
let count=0,read=0,hits=0,fp=0
for (const scene of data.cases) {
  assert.equal(Object.keys(scene.videos).length,8)
  for(const v of Object.values(scene.videos)){
    assert.ok(v.base64.length>100)
    count++
    if (v.clean==null) continue
    if (v.control) fp++
    else {read++;hits+=Number(Math.abs(v.clean-scene.t90)<.50)}
  }
}
const actual=data.results.total.total.clean
assert.equal(count,1440)
assert.equal(read,actual.read)
assert.equal(hits,actual.hits)
assert.equal(fp,actual.fp)
show(-1)
assert.equal(s.index,180)
$('next').onclick()
assert.equal(s.index,1)
$('release').onclick()
assert.equal(a.currentTime,b.currentTime)
assert.equal(a.currentTime,s.onset)
$('position').value=4.2
$('position').oninput()
assert.equal(a.currentTime,4.2)
assert.equal(b.currentTime,4.2)
$('left').value='AA_n'
$('left').onchange()
assert.ok($('aResult').innerHTML.includes('Control sin relleno'))
assert.ok(a.src.startsWith('data:video/mp4')&&a.src!==b.src)
for(const el of document.querySelectorAll('[data-set]')){
  el.onclick()
  assert.ok($('metrics').innerHTML.includes(' / '+data.results[el.dataset.set].total.clean.n+' ·'))
  assert.equal(el['aria-pressed'],'true')
}
for(const k of ['pooled','0–3','3–4','4–5','5–6','6+']){
  $('scope').value=k
  $('scope').onchange()
  const v=k==='pooled'?data.summary.total.clean:data.summary.duration[k].clean
  assert.ok($('metrics').innerHTML.includes(v.hits+' / '+v.n))
  assert.equal($('sets').style.display,'none')
}
$('scope').value='final'
$('scope').onchange()
assert.equal($('sets').style.display,'flex')
`,env)
console.log('Visor de 1.440 clips verificado, incluidos navegación, reloj, avisos y filtros.')
