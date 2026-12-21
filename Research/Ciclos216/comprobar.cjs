const {chromium}=require('playwright-core'),path=require('node:path'),assert=require('node:assert/strict'),url=require('node:url'),fs=require('node:fs');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{for(const width of [375,1120]){
 const page=await b.newPage({viewport:{width,height:1130},offline:true}),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.goto(url.pathToFileURL(path.resolve('Panel.html')).href);
 assert.deepEqual(errors,[]);
 const check=await page.evaluate(()=>{
 const answer={};
 for(const k of Object.keys(D.series)){
 $('bank').value=k;overview();
 if(document.documentElement.scrollWidth>innerWidth)throw Error('Desborde general');
 answer[k]=[...$('overview').querySelectorAll('tbody tr')].map(tr=>[1,3,6].map(i=>+tr.children[i].textContent));
 for (const f of Object.keys(filters)){
  $('filter').value=f;select();
  if(F.length>1){$('next').click();if(idx!==1)throw Error('paso');$('prev').click();if(idx!==0)throw Error('retroceso')}
  if($('detail').innerHTML.includes('NaN'))throw Error('fecha');
 }
 }
 for(let i=0;i<6;i++){$('range').value=i;timing();if(+$('timing').querySelector('tbody tr:last-child td:nth-child(2)').textContent!==D.timing['219'].by[i])throw Error('tiempo')}
 $('bank').value='total';overview();return answer
 });
 const result=JSON.parse(fs.readFileSync('Resultado.json','utf8'));
 for(const [k,values] of Object.entries(check)){
 assert.deepEqual(values,['214','220'].map(id=>{const g=result.sets[k][id];return [g.valid,g.hit,g.fp]}))
 }
 assert.deepEqual(errors,[]);
 if(process.env.SHOTS)await page.screenshot({path:path.join(process.env.SHOTS,width+'.png'),fullPage:true});
 console.log(width,Object.keys(check).length,'series, 6 filtros y 6 plazos verificados');
 await page.close();
 }}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
