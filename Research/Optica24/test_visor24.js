const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
const el={bank:{selectedIndex:0},group:{add(){}},variant:{options:[],add(x){this.options.push(x.value)}}};
vm.runInNewContext(src,{document:{getElementById:k=>el[k]??={}},Option:class{constructor(t,v){this.value=v}}});
let n=0;
for(let i=0;i<72;i++)for(let k of el.variant.options){
 el.group.value=i;el.variant.value=k;el.group.onchange();
 assert.match(el.photo.src,/^data:image\/jpeg;base64,/);
 assert.equal(el.blood.innerHTML.match(/<rect /g).length,25);
 assert.equal(el.shine.innerHTML.match(/<rect /g).length,25);
 for(let v of Object.values(el))assert(!/NaN|undefined|Infinity/.test([v.textContent,v.innerHTML].join(' ')));
 n++;
}
assert.equal(n,864);
el.fail.onclick();assert.match(el.status.textContent,/Falso positivo/);
for(let i=0;i<=1;i++){el.bank.selectedIndex=i;el.bank.onchange();assert.equal(el.results.innerHTML.match(/<tr>/g).length,i?4:2)}
console.log('864 vistas, mapas, control falso positivo y dos bancos verificados.');
