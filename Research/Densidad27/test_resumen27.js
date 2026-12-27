const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const script=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
const els={bank:{value:'examen'},version:{value:'combined'}};
vm.runInNewContext(script,{document:{getElementById:k=>els[k]??={}}});
assert.equal(els.bins.innerHTML.match(/<tr /g).length,5);
assert.equal(els.light.innerHTML.match(/<tr /g).length,3);
for(const [i,k] of ['examen','reto','interferencia'].entries()){
 els.bank.value=k;els.bank.onchange();
 assert.equal(els.open.href,['Examen.html','Focos.html','Laboratorio.html'][i]);
 for(const [j,m] of ['combined','cauto','estricto'].entries()){
  els.version.value=m;els.version.onchange();
  const hits=[[529,509,472],[203,197,174],[112,109,93]][i][j];
  const fp=[[2,2,2],[90,70,46],[54,35,18]][i][j];
  assert(els.stats.innerHTML.includes('→ '+hits+'</b>'));
  assert(els.stats.innerHTML.includes('→ '+fp+'</b>'));
  assert.equal(els.rows.innerHTML.match(/<tr /g).length,4);
  assert.equal(els.rows.innerHTML.match(/class="active"/g).length,1);
  assert(!/NaN|Infinity|undefined/.test(JSON.stringify(els)));
 }
}
console.log('Panel de comparación comprobado en las nueve combinaciones.');
