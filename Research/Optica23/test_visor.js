const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
const inputs={time:{value:'21'},angle:{value:'11'},layer:{selectedIndex:0},group:{value:'variant'},cursor:{setAttribute(k,v){this[k]=v}}};
const doc={getElementById(id){return inputs[id]??={}}};
let next=null;
const ctx=vm.createContext({document:doc,setInterval(fn){next=fn;return 1},clearInterval(){next=null}});
vm.runInContext(source,ctx);
function validate(){
 for(const x of Object.values(inputs)){
  const str=[x.innerHTML,x.textContent,x.transform].filter(Boolean).join(' ');
  assert(!/NaN|undefined|Infinity/.test(str));
 }
}
for(let i=0;i<108;i++){
 inputs.time.value=String(i);inputs.time.oninput();
 assert.match(inputs.clip.src,/^data:image\/jpeg;base64,/);
 validate();
}
inputs.play.onclick();next();assert.equal(inputs.time.value,1);inputs.play.onclick();assert.equal(next,null);
for(let i=0;i<17;i++)for(let j=0;j<4;j++){
 inputs.angle.value=String(i);inputs.layer.selectedIndex=j;inputs.layer.onchange();
 assert.match(inputs.surface.src,/^data:image\/jpeg;base64,/);
 validate();
}
for(const kind of ['variant','duration']){
 inputs.group.value=kind;inputs.group.onchange();validate();
 assert.equal(inputs.rows.innerHTML.match(/<tr>/g).length,kind=='variant'?7:6);
}
console.log('108 instantes, reproducción, 68 vistas y dos tablas verificadas');
