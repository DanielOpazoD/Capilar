#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export WORK43="$work"
"$p" - <<'PY'
from pathlib import Path
from resumen43 import OUT
import os
work=Path(os.environ['WORK43'])
raw=(OUT/'Capilar43.html').read_text()
page=raw.replace('</script>',"""
for(const stage of Array.from($('trial').options)){
 $('trial').value=stage.value;refresh()
 for(const k of Array.from($('subset').options)){
  $('subset').value=k.value;refresh()
  for(const w of Array.from($('margin').options)){
   $('margin').value=w.value;refresh()
   const rows=d[stage.value].metrics[k.value+w.value]
   if($('rows').children.length!==Object.keys(rows).length)throw Error('cantidad')
   if(+$('rows').children[1].children[5].textContent!==rows['43'].fp)throw Error('falsos')
   if(document.documentElement.scrollWidth>innerWidth)throw Error('ancho de tabla')
  }
 }
}
for(const opt of Array.from($('pair').options)){
 $('pair').value=opt.value;plot()
 if($('plot').querySelectorAll('polyline').length!==2)throw Error('curvas')
 if($('plot').innerHTML.includes('NaN'))throw Error('sin curva')
}
if(document.querySelector('main').innerText.match(/undefined|NaN|__CAPILAR__/))throw Error('campos')
if(document.documentElement.scrollWidth>innerWidth)throw Error('ancho final')
document.title='Verificado43'
</script>""")
(work/'screen.html').write_text(page)
(work/'movil.html').write_text('<body style="margin:0"><iframe style="border:none" src="screen.html" width="360" height="3200" onload="document.title=this.contentDocument.title"></iframe></body>')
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
 grep -q '<title>Verificado43</title>' "$work/dom-$page.txt"
 echo "Vistas verificadas en $page"
done
