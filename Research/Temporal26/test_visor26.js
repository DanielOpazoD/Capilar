const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const script=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
function element(){return {value:0,opts:[],readyState:4,currentTime:0,pause(){},play(){return Promise.resolve()},add(x){this.opts.push(x)},setAttribute(k,v){this[k]=v}}}
let els={clock:element()};
els.clock.value=.55;
const env={document:{getElementById:k=>els[k]??=element()},Option:class {constructor(t,v){this.value=v}},
           cancelAnimationFrame(){},requestAnimationFrame(){}};
vm.runInNewContext(script,env);
const cross=process.argv[2].endsWith('/Relojes.html');
const count=els.scene.opts.length; assert.equal(count,process.argv[2].endsWith('/Replica.html')?96:cross?336:120);
let pairs=0;
const videos=new Set();
for(let i=0;i<count;i++){
 els.scene.value=i;els.scene.onchange();
 for(let m=0;m<3;m++){
  els['m'+m].onclick();
  const disabled=cross?m!==2:m===2;
  for(let a=0;a<(disabled?1:2);a++){
   if(a)els.alt.onclick();
   assert.equal(els.alt.disabled,disabled);
   assert.equal(els['m'+m]['aria-pressed'],'true');
   for(let v of [els.v0,els.v1]){
    v.onloadedmetadata();
    assert.match(v.src,/^data:video\/mp4;base64,/);
    assert.equal(Buffer.from(v.src.split(',')[1],'base64').subarray(4,8).toString(),'ftyp');
    videos.add(v.src);
   }
   for(let t of [-1.5,0,2.75,14.9]){
    els.clock.value=t;els.clock.oninput();
    assert.equal(els.v0.currentTime,els.v1.currentTime);assert(els.v0.currentTime>=0);
    for(let e of Object.values(els))assert(!/NaN|undefined|Infinity/.test([e.innerHTML,e.textContent,e.transform].join(' ')));
   }
   pairs++;
  }
 }
}
assert.equal(els.rows.innerHTML.match(/<tr>/g).length,count===96?3:6);
assert.equal(els.bins.innerHTML.match(/<tr>/g).length,5);
els.next.onclick();assert.equal(+els.scene.value,0);els.prev.onclick();assert.equal(+els.scene.value,count-1);
els.zero.onclick();assert.equal(+els.clock.value,0);
console.log('Vídeos únicos',videos.size,'parejas',pairs,'posiciones sincronizadas',pairs*4);
