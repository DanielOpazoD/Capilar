const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const script=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
function element(){return {value:0,opts:[],style:{},checked:true,readyState:4,currentTime:0,
 pause(){},play(){return Promise.resolve()},add(x){this.opts.push(x)},setAttribute(k,v){this[k]=v}}}
const els={clock:element()};
els.clock.value=.64;
const env={document:{getElementById:k=>els[k]??=element()},Option:class {constructor(t,v){this.value=v}},
           cancelAnimationFrame(){},requestAnimationFrame(){}};
vm.runInNewContext(script,env);
const lab=process.argv[2].endsWith('Laboratorio.html');
const reto=process.argv[2].endsWith('Focos.html');
const n=lab?96:reto?240:300, m=lab?6:reto?3:7;
assert.equal(els.scene.opts.length,n);assert.equal(els.variant.opts.length,m);
assert.equal(els.rows.innerHTML.match(/<tr>/g).length,m);
const videos=new Set();
let points=0,fp=0,main=0,strict=0;
for(let i=0;i<n;i++){
 els.scene.value=i;els.scene.onchange();
 for(let j=0;j<m;j++){
  els.variant.value=j;els.variant.onchange();
  const v=els.video;
  v.onloadedmetadata();
  assert.match(v.src,/^data:video\/mp4;base64,/);
  assert.equal(Buffer.from(v.src.split(',')[1],'base64').subarray(4,8).toString(),'ftyp');
  videos.add(v.src);
  if(els.readout.textContent.includes('Falso positivo'))fp++;
  if(els.readout.textContent.includes('Falso positivo.'))main++;
  els.filter.value='strict';els.filter.onchange();
  if(els.readout.textContent.includes('Falso positivo.'))strict++;
  els.filter.value='safe';els.filter.onchange();
  if(els.markers.innerHTML){
    assert.equal(els.markers.innerHTML.match(/<circle /g).length,52);points++;
  }
  for(const t of [-1.5,0,1,12.5,14.85]){
    els.clock.value=t;els.clock.oninput();
    assert(v.currentTime>=0);
    if(t<0)assert.equal(els.markers.style.display,'none');
    for(const e of Object.values(els))assert(!/NaN|undefined|Infinity/.test([e.innerHTML,e.textContent,e.transform].join(' ')));
  }
 }
}
assert.equal(videos.size,n*m);assert.equal(points,lab?538:reto?662:1975);assert.equal(fp,lab?54:reto?90:2);
assert.equal(main,lab?35:reto?70:2);assert.equal(strict,lab?18:reto?46:2);
els.next.onclick();assert.equal(+els.scene.value,0);els.prev.onclick();assert.equal(+els.scene.value,n-1);
els.zero.onclick();assert.equal(+els.clock.value,0);
els.visible.checked=false;els.visible.onchange();assert.equal(els.markers.style.display,'none');
console.log('Vídeos únicos',videos.size,'con seguimiento',points,'posiciones',videos.size*5,'falsos positivos',fp);
