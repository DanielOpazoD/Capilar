#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export WORK41="$work"
"$p" - <<'PY'
from pathlib import Path
import os
work=Path(os.environ['WORK41'])
raw=(work.parents[2]/'outputs/Capilar-41/Capilar41.html').read_text()
page=raw.replace('</script>',"""
for(const b of byId('ref').children)for(const m of byId('mode').children){
 b.click()
 m.click()
 const row=byId('window').querySelector('.sel').children
 const z=data.windows[state.ref].cells[state.mode]['41C']
 if(+row[3].textContent!==z.hits||row[1].textContent!==z.measured+' / '+z.n)throw Error('tabla')
}
for(const opt of byId('photo').options){
 byId('photo').value=opt.value
 photo()
 if(byId('bars').children.length!==5)throw Error('barras')
}
for(const d of document.querySelectorAll('details'))d.open=true
for(let i=0;i<story.length;i++){
 slider.value=i
 plot()
 if(byId('plot').querySelectorAll('polyline').length!==2)throw Error('curvas')
 if(!byId('point').innerText.includes('Segundo '+story[i].tick))throw Error('instante')
 if(document.documentElement.scrollWidth>innerWidth)throw Error('desborde')
 if(document.querySelector('main').innerText.match(/undefined|NaN|__RESULTADOS__/))throw Error('cifra')
}
document.title='Verificado41'
</script>""")
(work/'screen.html').write_text(page)
(work/'movil.html').write_text('<body style="margin:0"><iframe style="border:none" src="screen.html" width="360" height="2600" onload="document.title=this.contentDocument.title"></iframe></body>')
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
 grep -q '<title>Verificado41</title>' "$work/dom-$page.txt"
 echo "Vistas verificadas en $page"
done
