let signal=null,reading=0;
for(let i=0;i<13;i++)$('zone').append(new Option('Zona '+(i+1)+(i===6?' · Centro':''),i));
function validate450(d){
  const check=ok=>{if(!ok)throw Error('Serie no válida')};
  const uint=(n,max=1e7)=>Number.isInteger(n)&&n>=0&&n<=max;
  check(d.schema==='capilar-signal-450'&&d.pixelsPerZone===729&&Array.isArray(d.frames)&&d.frames.length>=2&&d.frames.length<=1200&&d.frames.length===d.pairs);
  check(uint(d.dropped)&&uint(d.skipped)&&Array.isArray(d.originUSByZone)&&d.originUSByZone.length===13);
  let last=null,gaps=0,offset=0,origins=Array(13).fill(null);
  for(const f of d.frames){
    check(uint(f.cameraUS,39999999)&&uint(f.movieUS,40004999)&&Math.abs(f.cameraUS-f.movieUS)<=4000);
    offset=Math.max(offset,Math.abs(f.cameraUS-f.movieUS));
    check(!last||(f.cameraUS>last.cameraUS&&f.movieUS>last.movieUS));
    check(f.gap===Boolean(last&&Math.max(f.cameraUS-last.cameraUS,f.movieUS-last.movieUS)>50000));
    gaps+=Number(f.gap);last=f;
    check(Array.isArray(f.zones)&&f.zones.length===13&&Array.isArray(f.issues)&&new Set(f.issues).size===f.issues.length);
    check(f.issues.every(s=>['unconfirmed','exposure','balance','focus','lost'].includes(s)));
    const issue=f.issues.some(s=>s!=='lost')?'unstable':f.issues.length?'lost':null;
    f.zones.forEach((z,j)=>{
      check(issue?z.status===issue:['paired','movieClipped','weakTexture','ambiguous','edge','mismatch','cameraClipped','bothClipped'].includes(z.status));
      for(const k of ['camera','movie']){
        const use=z.status==='paired'||(k==='camera'&&z.status==='movieClipped');
        check(use?(Array.isArray(z[k])&&z[k].length===3&&z[k].every(v=>Number.isInteger(v)&&Math.abs(v)<=185895)):!(k in z));
      }
      if(z.camera&&origins[j]===null){check(z.camera.every(v=>v===0));origins[j]=f.cameraUS}
    });
  }
  check(offset===d.maximumOffsetUS&&gaps===d.gaps&&origins.some(v=>v!==null)&&origins.every((v,j)=>d.originUSByZone[j]===v));
}
function show450(){
  if(!signal)return;
  const j=Number($('zone').value),frames=signal.frames;
  const pairs=frames.filter(f=>f.zones[j].status==='paired');
  $('status').textContent=pairs.length+' de '+frames.length+' pares útiles en esta zona. Saltos de tiempo en toda la toma, '+signal.gaps+'.';
  $('signals').hidden=pairs.length<2;
  if(pairs.length<2)return;
  const val=v=>(v[0]-v[1])/729,all=pairs.flatMap(f=>[val(f.zones[j].camera),val(f.zones[j].movie)]);
  const lo=Math.floor(Math.min(...all,0)),hi=Math.max(lo+1,Math.ceil(Math.max(...all,0)));
  const end=Math.max(frames.at(-1).cameraUS,frames.at(-1).movieUS),x=t=>64+t/end*740,y=v=>202-184*(v-lo)/(hi-lo);
  let html='';
  for(let i=0;i<=4;i++){
    const t=end*i/4,v=lo+(hi-lo)*i/4;
    html+='<text x="'+x(t)+'" y="227" text-anchor="middle">'+num(t/1e6,2)+' s</text><text x="56" y="'+(y(v)+5)+'" text-anchor="end">'+num(v,2)+'</text><path d="M64 '+y(v)+'H804" stroke="#dce7e5"/>';
  }
  for(const k of ['movie','camera']){
    let path='',move=true;
    for(const f of frames){
      if(f.zones[j].status!=='paired'){move=true;continue}
      path+=(move||f.gap?'M':'L')+x(f[k+'US'])+' '+y(val(f.zones[j][k]));move=false;
    }
    html+='<path d="'+path+'" fill="none" stroke="'+(k==='camera'?'#007971':'#be6024')+'" stroke-width="1.8"/>';
  }
  $('signalsPlot').innerHTML='<g fill="#3c5965" font-size="13">'+html+'</g>';
}
function reset450(){
  reading++;signal=null;$('signals').hidden=true;$('signalsPlot').replaceChildren();
  $('zone').disabled=true;$('zone').value='6';$('status').textContent='';
}
$('zone').onchange=show450;
$('clear').onclick=()=>{reset450();$('file').value=''};
$('file').onchange=async()=>{
  reset450();const f=$('file').files[0],id=reading;if(!f)return;
  try{
    if(f.size>12000000)throw Error();
    const data=JSON.parse(await f.text());if(id!==reading)return;
    validate450(data);signal=data;$('zone').disabled=false;show450();
  }catch{
    if(id===reading){reset450();$('status').textContent='No se pudo verificar la serie 450. Elige el JSON por cuadro.'}
  }
};
window.addEventListener('pagehide',()=>$('clear').click());reset450();
