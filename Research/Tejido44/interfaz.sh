#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export WORK44="$work"
"$p" - <<'PY'
from pathlib import Path
from resumen44 import OUT
import os
work=Path(os.environ['WORK44'])
raw=Path(os.environ.get('PANEL44',OUT/'Capilar44.html')).read_text()
check="""
let count=0
for(const option of Array.from(get('trial').options)){
 get('trial').value=option.value
 select()
 for(const choice of Array.from(get('group').options)){
  get('group').value=choice.value
  for(const w of Array.from(get('time').options)){
   get('time').value=w.value
   refresh()
   const metrics=data[option.value].metrics[choice.value]
   const rows=get('rows').children
   if(rows.length!==Object.keys(metrics).length)throw Error('faltan motores')
   for(const row of Array.from(rows)){
    const k=row.cells[0].textContent.replace('44 sin rápido','sin_rapido')
    const m=metrics[k],l=+w.value
    const expected=l===100?[m.accepted,m.hits]:m.limits[l.toFixed(1)]
    if(+row.cells[1].textContent!==expected[0]||+row.cells[4].textContent!==expected[1])throw Error('cifra discrepante')
    if(k===get('focus').textContent&&get('graph').querySelectorAll('circle').length!==expected[0])throw Error('puntos')
    if(m.negative&&+row.cells[6].textContent!==m.negative_fp)throw Error('falsos')
    if(m.positive&&+row.cells[7].textContent!==m.early)throw Error('prematuros')
   }
   if(document.documentElement.scrollWidth>innerWidth)throw Error('ancho')
   if(document.querySelector('main').innerText.match(/NaN|undefined|Infinity/))throw Error('valores ausentes')
   count++
  }
 }
}
document.title='Verificado44 '+count
"""
(work/'prueba.html').write_text(raw.replace('</script>',check+'</script>'))
(work/'movil.html').write_text('<body style="margin:0"><iframe style="border:none" src="prueba.html" width="360" height="2800" onload="document.title=this.contentDocument.title"></iframe></body>')
PY
profile="$(mktemp -d "$work/vista.XXXXXXXX")"
trap 'rm -rf "$profile"' EXIT
browser="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for shell in "$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell; do
 if test -x "$shell"; then browser="$shell"; fi
done
for item in 'prueba 1150,2080' 'movil 520,1920'; do
 read -r page size <<< "$item"
 "$browser" --headless --disable-gpu --disable-background-networking --no-first-run --user-data-dir="$profile/$page" --allow-file-access-from-files --window-size="$size" --dump-dom "file://$work/$page.html" > "$work/dom-$page.txt" 2>"$work/screen-$page.log"
 grep -oE '<title>Verificado44 [0-9]+</title>' "$work/dom-$page.txt"
done
