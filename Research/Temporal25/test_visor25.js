const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
const video=()=>({currentTime:0,pause(){},play(){return Promise.resolve()}});
const el={clock:{value:.45},scene:{opts:[],add(x){this.opts.push(x)}},fast:video(),slow:video(),curve:{value:'b'},cursor:{setAttribute(k,v){this[k]=v}}};
vm.runInNewContext(src,{document:{getElementById:k=>el[k]??={}},Option:class {constructor(t,v){this.value=v}},cancelAnimationFrame(){},requestAnimationFrame(){}});
assert.equal(el.scene.opts.length,72);
let n=0;
for(let i=0;i<72;i++){
 el.scene.value=i;el.scene.onchange();el.fast.onloadedmetadata();el.slow.onloadedmetadata();
 for(let v of [el.fast,el.slow]){
  assert.match(v.src,/^data:video\/mp4;base64,/);
  assert.equal(Buffer.from(v.src.split(',')[1],'base64').subarray(4,8).toString(),'ftyp');
 }
 for(let c of ['b','g','pos','light']){
  el.curve.value=c;el.curve.onchange();
  for(let t of [-.9,0,2.5,13.87]){
   el.clock.value=t;el.clock.oninput();assert.equal(el.fast.currentTime,el.slow.currentTime);
   for(let v of Object.values(el))assert(!/undefined|Infinity|NaN/.test([v.innerHTML,v.textContent,v.transform].join(' ')));
  }
  n++;
 }
}
assert.equal(el.rows.innerHTML.match(/<tr>/g).length,8);
console.log('144 archivos MP4, '+n+' gráficos y 1.152 posiciones sincronizadas comprobados');
