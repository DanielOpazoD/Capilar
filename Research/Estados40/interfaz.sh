#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export WORK40="$work"
"$p" - <<'PY'
from pathlib import Path
import os
work=Path(os.environ['WORK40'])
raw=(work.parents[2]/'outputs/Capilar-40/Capilar40.html').read_text()
page=raw.replace('</script>',"""
for(let j=0;j<3;j++){
 byId('baseC').children[j].click()
 const stats=j===0?historical.locks['40C'].stats:historical[j===1?'t90':'t99'].files['40C']
 if(+byId('historicTable').querySelector('.focus').children[3].textContent!==stats.hits)throw Error('histórico')
}
historic(0)
for(let b=0;b<2;b++)for(let r=0;r<2;r++)for(let m=0;m<5;m++){
 byId('bank').children[b].click()
 byId('ref').children[r].click()
 byId('mode').children[m].click()
 const bank=banks[b],v=bank.result[r?'t99':'t90']
 const a=(m===0?v.files:m===4?v.cuts:Object.values(v.margins)[m-1])[bank.key]
 const t=byId('table').querySelector('.focus')
 if(+t.children[3].textContent!==a.hits||t.children[1].textContent!==a.measured+' / '+a.n)throw Error('cifras')
 if(byId('bars').children.length!==4)throw Error('estados')
 for(const d of document.querySelectorAll('details'))d.open=true
 if(document.documentElement.scrollWidth>window.innerWidth)throw Error('ancho')
 if(document.querySelector('main').textContent.match(/undefined|NaN|__DATOS__/))throw Error('datos')
 for(const d of document.querySelectorAll('details'))d.open=false
}
for(let b=0;b<2;b++){
 byId('bank').children[b].click()
 for(let i=0;i<banks[b].examples.length;i++){
  byId('sample').value=i
  selectPair()
  for (const instant of [7,23,39]){
   byId('slider').value=instant
   plot()
   if(byId('twins').children.length!==2||byId('graph').querySelectorAll('polyline').length!==2)throw Error('pares')
  }
 }
}
byId('bank').children[0].click()
byId('ref').children[0].click()
byId('mode').children[0].click()
document.title='Verificado40'
</script>""")
(work/'screen.html').write_text(page)
(work/'movil.html').write_text('<body style="margin:0"><iframe style="border:none" src="screen.html" width="390" height="2500" onload="document.title=this.contentDocument.title"></iframe></body>')
PY
# Un perfil temporal independiente evita que se reutilice la sesión del navegador personal.
profile="$(mktemp -d "$work/vista.XXXXXXXX")"
trap 'rm -rf "$profile"' EXIT
browser="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for shell in "$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell; do
 if test -x "$shell"; then browser="$shell"; fi
done
for item in 'screen 1150,2080' 'movil 520,1920'; do
 read -r page size <<< "$item"
 "$browser" --headless --disable-gpu --disable-background-networking --no-first-run --user-data-dir="$profile/$page" --allow-file-access-from-files --window-size="$size" --dump-dom "file://$work/$page.html" > "$work/dom-$page.txt" 2>"$work/screen-$page.log"
 grep -q '<title>Verificado40</title>' "$work/dom-$page.txt"
 echo "Vistas verificadas en $page"
done
