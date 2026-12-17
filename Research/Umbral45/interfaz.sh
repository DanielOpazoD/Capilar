#!/bin/bash
# Prueba de interfaz local y recuentos de tabla, con dos tamaños de pantalla.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export WORK45="$work"
"$p" - <<'PY'
from pathlib import Path
from resumen45 import OUT
import os
work=Path(os.environ['WORK45'])
raw=(OUT/'Capilar45.html').read_text()
check="""
try {
 if($('trial').value!=='final'||!$('rows').innerText.includes('45E'))throw Error('vista inicial')
 let total=0
 for (const key in data) {
   $('trial').value=key
   select()
   for(const opt of Array.from($('group').options)){
    $('group').value=opt.value
    const times=opt.value==='total'?Array.from($('deadline').options).map(o=>o.value):['']
    for(const t of times){
     $('deadline').value=t
     refresh()
     const tab=t?data[key].windows[t]:data[key].metrics[opt.value]
     const rows=Array.from($('rows').children)
     if(rows.length!==Object.keys(tab).length)throw Error('faltan motores')
     for(const r of rows){
       const m=Object.keys(modes).find(k=>modes[k]===r.children[0].textContent)
       const q=tab[m]
       if(r.children[2].textContent!==pct(q.accepted,q.positive)||Number(r.children[6].textContent)!==q.fp||r.children[4].textContent!==sec(q.mae)) throw Error('conteo')
     }
     if(document.documentElement.scrollWidth>innerWidth+1)throw Error('desborde')
     total++
    }
   }
 }
 for(let j=0;j<samples.length;j++){
  $('example').value=String(j)
  render()
  seek.value='5';seek.oninput()
  if(!Number.isFinite(Number($('cursor').getAttribute('x1')))||!$('time').textContent.includes('5,00'))throw Error('cursor')
  if($('chart').innerHTML.includes('NaN')||!$('result').textContent)throw Error('gráfico')
 }
 $('trial').value='final';select()
 $('example').value='0';render()
 document.title='Verificado45 '+total
} catch(err){document.title=String(err)}
"""
base='<base href="'+OUT.as_uri()+'/">'
(work/'prueba.html').write_text(raw.replace('<head>','<head>'+base).replace('</script>',check+'</script>'))
(work/'movil.html').write_text('<body style="margin:0"><iframe style="border:none" src="prueba.html" width="360" height="2800" onload="document.title=this.contentDocument.title"></iframe></body>')
PY
profile="$(mktemp -d "$work/vista.XXXXXXXX")"
trap 'rm -rf "$profile"' EXIT
browser="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if [ ! -x "$browser" ]; then
 for runner in "$HOME"/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell; do
  if test -x "$runner"; then browser="$runner"; fi
 done
fi
for item in 'prueba 1180,1720' 'movil 480,2340'; do
 read -r page size <<< "$item"
 "$browser" --headless --disable-gpu --disable-background-networking --no-first-run --user-data-dir="$profile/$page" --allow-file-access-from-files --window-size="$size" --screenshot="$work/$page.png" --virtual-time-budget=2200 --dump-dom "file://$work/$page.html" > "$work/dom-$page.txt" 2>"$work/screen-$page.log"
 grep -oE '<title>Verificado45 [0-9]+</title>' "$work/dom-$page.txt"
done
