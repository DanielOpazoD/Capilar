#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export WORK42="$work"
"$p" - <<'PY'
from pathlib import Path
import os
work=Path(os.environ['WORK42'])
raw=(work.parents[2]/'outputs/Capilar-42/Piloto42.html').read_text()
page=raw.replace('</script>',"""
for(const opt of $('scope').options){
 $('scope').value=opt.value
 table()
 if($('metrics').children.length!==7)throw Error('filas')
 if(+$('metrics').querySelector('.accent').children[2].textContent!==D.rows[opt.value]['42'].hits)throw Error('aciertos')
}
for(const opt of hand.options){
 hand.value=opt.value
 plot()
 if($('graph').querySelectorAll('polyline').length!==3)throw Error('curvas')
 if(document.documentElement.scrollWidth>innerWidth)throw Error('ancho')
 if(document.querySelector('main').innerText.match(/undefined|NaN|__DATA__/))throw Error('campos')
}
document.title='Verificado42'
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
 grep -q '<title>Verificado42</title>' "$work/dom-$page.txt"
 echo "Vistas verificadas en $page"
done
