#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export WORK39="$work"
"$p" - <<'PY'
from pathlib import Path
import os
work=Path(os.environ['WORK39'])
raw=(work.parents[2]/'outputs/Capilar-39/Capilar39.html').read_text()
page=raw.replace('</script>',"""
for(let b=0;b<data.length;b++)for(let j=0;j<2;j++)for(let k=0;k<4;k++){
 id('bank').children[b].click();
 id('ref').children[j].click();
 id('dt').children[k].click();
 const snap=data[b].metrics[j?'t99':'t90'];
 const a=(k?Object.values(snap.windows)[k-1]:snap.pooled)[['39','39B','39C'][b]];
 const row=document.querySelector('#metrics .new');
 if(+row.children[1].textContent!==a.measured||+row.children[3].textContent!==a.hits)throw Error('recuento');
 if(document.querySelectorAll('#bars .track').length!==2)throw Error('barras');
 if(document.querySelector('main').textContent.match(/undefined|NaN|__DATA39__/))throw Error('campos');
 for(const d of document.querySelectorAll('details'))d.open=true;
 if(document.documentElement.scrollWidth>window.innerWidth)throw Error('desborde');
 for(const d of document.querySelectorAll('details'))d.open=false;
}
for(let b=0;b<data.length;b++){
 id('bank').children[b].click();
 for(let i=0;i<data[b].files.length;i++){
  id('sample').value=i;
  id('sample').onchange();
  if(id('example').querySelectorAll('tr').length!==3)throw Error('serie');
 }
}
id('bank').children[0].click();
id('ref').children[0].click();
id('dt').children[0].click();
document.title='Verificado39';
</script>""")
(work/'screen.html').write_text(page)
(work/'movil.html').write_text('<body style="margin:0"><iframe style="border:none" src="screen.html" width="390" height="1900" onload="document.title=this.contentDocument.title"></iframe></body>')
PY
for item in 'screen 1060,1690' 'movil 520,1920'; do
 read -r page size <<< "$item"
 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --disable-background-networking --no-first-run --user-data-dir="$work/chrome" --allow-file-access-from-files --window-size="$size" --screenshot="$work/$page.png" --dump-dom "file://$work/$page.html" > "$work/dom-$page.txt" 2>"$work/screen-$page.log"
 grep -q '<title>Verificado39</title>' "$work/dom-$page.txt"
 echo "Vistas verificadas en $page"
done
