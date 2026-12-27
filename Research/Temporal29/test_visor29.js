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
const env={document:{getElementById:el},requestAnimationFrame:()=>{},assert}
const program=html.split('<script>')[1].split('</script>')[0]
vm.runInNewContext(program+`
assert.equal(data.cases.length,72)
assert.equal($('band').value,'6+')
const ids=new Set()
for(let i=0;i<data.cases.length;i++){
  show(i)
  assert.ok(a.src.startsWith('data:video/mp4')&&a.src!==b.src)
  for(const [key,v] of Object.entries(s.videos)){
    assert.equal(v.clean==null,v.time29==null)
    assert.equal(v.control,v.t==null)
    assert.ok(v.base64.length>1000)
    assert.ok(!ids.has(v.id))
    ids.add(v.id)
    $('left').value=key
    $('left').onchange()
    assert.ok($('aResult').innerHTML.includes(v.control?'Control sin relleno':'T90 simulado'))
    assert.ok(!$('aResult').innerHTML.match(/NaN|undefined/))
  }
}
assert.equal(ids.size,592)
show(-1)
assert.equal(s.series,'inicio29')
$('next').onclick()
assert.equal(s.series,'lentos')
$('release').onclick()
assert.equal(a.currentTime,s.onset)
assert.equal(a.currentTime,b.currentTime)
$('position').value=4.2
$('position').oninput()
assert.equal(a.currentTime,4.2)
assert.equal(b.currentTime,4.2)
for(const k of ['total','lentos','camaras29','habitual29','inverso','colas29','inicio29','sensor29']){
 $('scope').value=k
 $('scope').onchange()
 const r=data.results[k]
 for(const band of ['all',...Object.keys(r.bands)]){
   $('band').value=band
   $('band').onchange()
   const d=band==='all'?r.total:r.bands[band]
   const v=d.time29
   if(v.n)assert.ok($('metrics').innerHTML.includes(v.hits+' / '+v.n+' · '+ratio(v.hits,v.n)))
   assert.ok($('metrics').innerHTML.includes(r.total.time29.fp+' / '+r.total.time29.controls))
   for(const id of ['metrics','effect','graph'])assert.ok(!($(id).innerHTML||$(id).textContent).match(/NaN|undefined/))
 }
}
$('shared').onclick()
assert.equal(s.series,'inicio29')
assert.equal($('left').value,'comun2')
assert.equal($('right').value,'comun3')
$('primary').onclick()
assert.equal($('scope').value,'lentos')
assert.equal($('band').value,'6–7,55')
$('graph').onclick({target:{closest:()=>({dataset:{band:'0–3'}})}})
assert.equal($('band').value,'0–3')
`,env)
console.log('Visor verificado en 72 combinaciones de filtros, 592 videos y reloj sincronizado.')
