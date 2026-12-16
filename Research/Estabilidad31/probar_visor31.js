const fs=require('node:fs')
const path=require('node:path')
const vm=require('node:vm')
const assert=require('node:assert/strict')
const dir=process.argv[2]
const html=fs.readFileSync(path.join(dir,'Capilar31.html'),'utf8')
const elements={}
const dom=id=>{
 assert.ok(html.includes('id="'+id+'"'))
 if(!elements[id]) elements[id]={style:{},value:'',paused:true,currentTime:0,
  pause(){this.paused=true},async play(){this.paused=false}}
 return elements[id]
}
dom('data').textContent=html.split('type="application/json">')[1].split('</script>')[0]
const data=JSON.parse(dom('data').textContent)
const context={document:{getElementById:dom},requestAnimationFrame:()=>1,cancelAnimationFrame:()=>{}}
vm.createContext(context)
vm.runInContext(html.split('<script>')[1].split('</script>')[0],context)
const names=['Resultados','Ventanas','Adaptacion']
const keys=[['old','main','testigo','pareado'],['r30_14','r30_24','r31_14','r31_24'],['short','long','fixed','main']]
for(let j=0;j<3;j++){
 dom('exam').value=String(j)
 const expected=JSON.parse(fs.readFileSync(path.join(dir,names[j]+'.json'),'utf8')).summary
 for(const [band,k] of [['','total'],['0,3','0_3'],['3,6',''],['0,6','short'],['6,8',j?'medium':'6_8'],['8,99',j?'long':'8_100'],['6,99',j?'':'slow']]){
  dom('band').value=band
  const results=context.refresh()
  assert.ok(!/NaN|undefined|Infinity/.test(dom('results').innerHTML))
  results.forEach((r,i)=>{
   const model=keys[j][i]
   if(expected[k]){
    assert.equal(r.n,expected[k][model].read)
    assert.equal(r.h,expected[k][model].hits)
   }
   assert.equal(r.fp,expected.total[model].fp)
  })
 }
}
async function test(){
 assert.equal(data.review.length,4)
 for(let i=0;i<data.review.length;i++){
  dom('clip').value=String(i)
  dom('clip').onchange()
  dom('onset').onclick()
  assert.equal(dom('left').currentTime,data.review[i].onset)
  dom('sec').value='4.25'
  dom('sec').oninput()
  assert.equal(dom('left').currentTime,dom('right').currentTime)
  assert.equal(dom('right').currentTime,data.review[i].onset+4.25)
  assert.notEqual(dom('left').src,dom('right').src)
  for(const v of data.review[i].videos)assert.equal(Buffer.from(v.data,'base64').subarray(4,8).toString(),'ftyp')
  await dom('start').onclick()
  assert.equal(dom('right').paused,false)
  await dom('start').onclick()
  assert.equal(dom('left').paused,true)
 }
 console.log('Comprobadas 21 combinaciones de filtros, 4 pares y sus controles')
}
test().catch(e=>{console.error(e);process.exitCode=1})
