// Verificar todos los cortes numéricos del HTML autónomo en un DOM mínimo.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const file=fs.readFileSync(process.argv[2],'utf8');
const group={replaceChildren(...items){this.items=items;this.value=items[0].value}};
const fields={group,phase:{value:'1'},rows:{},controls:{},time:{},numbers:{},status:{},
  reasons:{replaceChildren(){},insertRow(){return {insertCell(){return {style:{}}}}}}};
const globals=vm.createContext({document:{getElementById:id=>fields[id]},
  Option:class {constructor(label,value){this.value=value}}});
vm.runInContext(file.split('<script>')[1].split('</script>')[0],globals);
let tested=0;
for (const test of ['0','1']) {
  fields.phase.value=test;
  fields.phase.onchange();
  assert.equal(group.items.length,test==='1'?15:18);
  for(const {value} of group.items){
    group.value=value;
    group.onchange();
    const output=[fields.rows.innerHTML,fields.numbers.innerHTML,fields.controls.textContent,
      fields.time.textContent,fields.status.textContent].join(' ');
    assert(!/undefined|NaN|Infinity/.test(output));
    const [hit,total,interval,rejected]=Array.from(fields.numbers.innerHTML.matchAll(/<strong>(\d+)(?: \/ (\d+))?/g))
      .flatMap(match=>match.slice(1).filter(Boolean).map(Number));
    assert(hit+interval+rejected<=total);
    if(value==='ambos')assert.equal(total,test==='1'?960:720);
    tested++;
  }
}
console.log('Combinaciones comprobadas',tested);
