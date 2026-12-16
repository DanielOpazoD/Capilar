const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const file=fs.readFileSync(process.argv[2],'utf8');
const fields={scene:{add(){}},variant:{},plot:{},map:{},caption:{},why:{},rows:{}};
const ctx=vm.createContext({document:{getElementById:id=>fields[id]},Option:class {}});
vm.runInContext(file.split('<script>')[1].split('</script>')[0],ctx);
const variants=[...file.matchAll(/<option value="([^"]+)"/g)].map(match=>match[1]);
let count=0;
for(let scene=0;scene<32;scene++)for(let v of variants){
 fields.scene.value=String(scene);fields.variant.value=v;fields.variant.onchange();
 const html=[fields.plot.innerHTML,fields.map.innerHTML,fields.caption.textContent,fields.why.textContent,fields.rows.innerHTML].join(' ');
 assert(!/NaN|undefined|Infinity/.test(html));
 assert.equal((fields.map.innerHTML.match(/<rect/g)||[]).length,9);
 assert.equal((fields.plot.innerHTML.match(/<polyline/g)||[]).length,3);
 count++;
}
assert.equal(count,256);
console.log('Escenas y cambios comprobados',count);
