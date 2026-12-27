const fs=require('node:fs')
const vm=require('node:vm')
const assert=require('node:assert/strict')
const path=require('node:path')
const folder=process.argv[2]
const html=fs.readFileSync(path.join(folder,'Capilar.html'),'utf8')
const raw=html.split('id="data">')[1].split('</script>')[0]
const nodes={}
function el(id){
  if(!nodes[id]){
    assert.ok(html.includes('id="'+id+'"'))
    nodes[id]={value:'',style:{},currentTime:0,async play(){}}
  }
  return nodes[id]
}
el('data').textContent=raw
const context={document:{getElementById:el}}
vm.createContext(context)
vm.runInContext(html.split('<script>')[1].split('</script>')[0],context)
const banks=['','mezcla30','habitual30','final30','camara30','negativos30']
const exams=3
let combinations=0
for(let e=0;e<exams;e++){
  const name=e===2?'Resumen.json':e?'Comprobacion.json':'Resultados.json'
  const expected=JSON.parse(fs.readFileSync(path.join(folder,name),'utf8')).summary
  el('exam').value=String(e)
  for(const bank of banks){
    el('bank').value=bank
    for(const band of ['','0,3','3,4','4,5','5,6','6,8','8,100','6,100']){
      el('band').value=band
      for(const g of ['','0','1'])for(const v of ['','0','1']){
        el('glove').value=g
        el('neighbor').value=v
        const rows=context.refresh()
        assert.ok(!/NaN|undefined|Infinity/.test(el('metrics').innerHTML))
        assert.equal(rows.length,e===2?2:e?4:5)
        assert.ok(rows.every(x=>x.h<=x.m&&x.m<=x.n))
        combinations++
        if(!g&&!v&&(!band||(!bank&&band==='6,100'))){
          const keys=e===2?['old','main']:e?['old','main','contrast','joint']:['old','main','same','relaxed','compact']
          rows.forEach((x,i)=>{
            const ref=expected[bank||(band?'slow':'total')][keys[i]]
            assert.equal(x.n,ref.n)
            assert.equal(x.m,ref.read)
            assert.equal(x.h,ref.hits)
            assert.equal(x.fp,expected[bank||'total'][keys[i]].fp)
          })
        }
      }
    }
  }
}
el('reset').onclick()
assert.equal(el('exam').value,'2')
const data=JSON.parse(raw)
assert.equal(data.demo.length,6)
for(let i=0;i<data.demo.length;i++){
  el('clip').value=String(i)
  el('clip').onchange()
  el('start').onclick()
  assert.equal(el('video').currentTime,data.demo[i].onset)
  assert.ok(el('video').src.startsWith('data:video/mp4;base64,'))
  assert.ok(Buffer.from(data.demo[i].video,'base64').subarray(4,8).equals(Buffer.from('ftyp')))
}
console.log(combinations,'combinaciones de filtros y seis ejemplos comprobados')
