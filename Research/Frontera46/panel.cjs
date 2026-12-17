const {chromium}=require('playwright-core'), assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'), {resolve}=require('node:path');
(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 try{
 let p=await b.newPage({viewport:{width:1190,height:1080}});
 let err=[];p.on('pageerror',x=>err.push(x.toString()));
 await p.goto(pathToFileURL(resolve(process.env.Y,'Explorar.html')).href);
 for(let i=0;i<3;i++){
  await p.selectOption('#which',''+i);
  await p.waitForFunction(()=>vid.every(v=>v.readyState>1&&!v.seeking));
  console.log('par',i,await p.evaluate(()=>[sample.split,sample.t,sample.pair.map(q=>q.events[$('arm').value]?.at),$('forecast').textContent]));
  await p.click('#cross');await p.click('#late');await p.waitForFunction(()=>vid.every(v=>v.readyState>1&&!v.seeking));
  if(i===1){await p.click('#last');assert.ok((await p.textContent('#left')).includes('falso positivo'));await p.click('#press');assert.ok((await p.textContent('#a')).includes('Antes'))}
  if(i===0){await p.click('#early');await p.waitForTimeout(340);await p.screenshot({path:process.env.U+'/panel.png'});}
 }
 await p.click('#zoom'); console.log(await p.textContent('#a'),await p.textContent('#b'),await p.textContent('#left'),await p.textContent('#right'));
 await p.setViewportSize({width:390,height:845});assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 assert.deepEqual(err,[]);
 }finally{await b.close()}
})().catch(e=>{console.log(e);process.exitCode=1})
