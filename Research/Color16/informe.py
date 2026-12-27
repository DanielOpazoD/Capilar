"""Informe local de las pruebas técnicas con los datos cerrados."""
from pathlib import Path
import math
import csv
from html import escape
import json
import sys


def n(x,places=2):
    return f'{x:.{places}f}'.replace('.',',')


def percent(hits,total):
    return f'{hits}/{total} ({n(100*hits/total,1)} %)' if total else 'Sin lecturas'


def table(headers,body):
    head=''.join(f'<th>{escape(str(h))}</th>' for h in headers)
    rows=''.join('<tr>'+''.join(f'<td>{escape(str(v))}</td>' for v in row)+'</tr>' for row in body)
    return f'<div class="table"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


def interval_line(title,d):
    a,b=d['anterior'],d['modelo']
    return [title,d['n'],n(a['mediana'])+' s',n(b['mediana'])+' s',
        percent(a['dentro'],d['n']),percent(b['dentro'],d['n']),str(d['rescates'])+' / '+str(d['perdidas'])]


def wilson(x,n):
    if n==0:return 'Sin datos'
    z=1.96
    p=x/n
    denom=1+z*z/n
    middle=p+z*z/(2*n)
    span=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)
    return ' a '.join(f'{100*(middle+sign*span)/denom:.1f} %'.replace('.',',') for sign in (-1,1))


def make(root):
    res=json.loads((root/'evaluacion.json').read_text())
    counts=res['recuentos']
    g=res['generales']['total']
    pair=res['pares']
    checks=res['criterios']
    old,new=g['anterior'],g['modelo']
    html="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Capilar · Modelo de color</title>
    <style>
    body{margin:0;background:#f4f7f5;color:#163432;font:16px/1.55 system-ui,sans-serif;font-variant-numeric:tabular-nums}
    main{width:min(1120px,94vw);margin:0 auto;padding:42px 0 60px}p{max-width:860px}
    h1,h2{line-height:1.13;letter-spacing:-.04em}h1{font-size:clamp(30px,4.1vw,46px);margin:14px 0}h2{margin:34px 0 12px}
    a{color:#036458}small,aside{color:#485f5c}header{font-weight:700;color:#006459;letter-spacing:.1em;font-size:13px}
    .table{border-radius:11px;overflow:auto;background:#fff;margin-bottom:15px}table{border-collapse:collapse;width:100%;text-align:right;font-size:14px}
    th,td{padding:11px 14px}th:first-child,td:first-child{text-align:left}td{border-bottom:1px solid #deebe6;white-space:nowrap}th{background:#123e39;color:#fff}tr:nth-child(even){background:#eaf1ee}
    .cards{display:grid;gap:12px;grid-template-columns:repeat(3,1fr);margin:25px 0}.card{background:white;padding:18px;border-radius:12px}
    strong{color:#064e46}.card strong{font-size:28px;display:block;letter-spacing:-.03em}
    .note{border-left:4px solid #aa652a;padding:11px 18px;background:#f6eee5;color:#5e3d22}aside{font-size:14px}
    @media(max-width:690px){.cards{grid-template-columns:1fr}.card{padding:12px}main{padding-top:20px}}@media print{body{background:#fff}main{width:100%}table{font-size:11px}td,th{padding:6px}.table{break-inside:avoid}h2{break-after:avoid}}
    </style><main><header>CAPILAR · RONDA 16 · INVESTIGACIÓN</header>
    <h1>Tiempo al 90 % de recuperación del color</h1>
    <p>El tiempo se cuenta desde el primer movimiento de retirada. Se compara el rango original con el que estima el nuevo modelo, sin modificar el T90 observado ni el dedo elegido.</p>"""
    html+='<div class="cards">'
    for label,value,note in [('Ancho mediano del intervalo',n(old['mediana'])+' → '+n(new['mediana'])+' s','Series generales'),
             ('Intervalos con el tiempo de referencia',n(100*old['cobertura'],1)+' → '+n(100*new['cobertura'],1)+' %','Todas las lecturas generales'),
             ('Avisos con reflejo fijo',str(pair['fijo']['avisos'])+' de '+str(pair['fijo']['n']),'Tomas con lectura en la prueba pareada')]:
        html+=f'<div class="card">{label}<strong>{value}</strong><small>{note}</small></div>'
    html+='</div><p class="note">Todos los vídeos son simulados. Las cifras de cobertura describen el banco de pruebas. No hay validación clínica ni comparación con observadores humanos en esta ronda.</p>'
    html+='<h2>¿Cuántos vídeos recibieron una lectura?</h2>'
    lines=[]
    counts['general']={tag:{key:counts['prueba'][tag][key]+counts['replica'][tag][key]
                            for key in counts['prueba'][tag]} for tag in ('completo','control','corte')}
    for k,label in [('general','Ambas generales'),('prueba','Prueba general'),('replica','Réplica general'),('largas','Tiempos de 5 a 10 s')]:
        a,b,c=[counts[k][tag] for tag in ['completo','control','corte']]
        lines.append([label,percent(a['lecturas'],a['total']),a['cifras'],a['lecturas']-a['cifras'],
                      percent(a['aciertos'],a['cifras']),percent(b['lecturas'],b['total']),percent(c['cifras'],c['total'])])
    html+=table(['Serie','Con lectura','Con cifra','Solo intervalo','Cifras en margen','Falsos positivos','Cifras en cortes'],lines)
    html+='<aside>Las lecturas incluyen intervalos. Se cuenta como falso positivo cualquier lectura sobre un control. El margen de una cifra es el mayor entre 0,15 s y el 5 % del tiempo de referencia.</aside>'
    html+='<h2>¿Mejoró el intervalo?</h2>'
    labels=[('Prueba',res['prueba']['total']),('Réplica',res['replica']['total']),('Generales',g),('Solo intervalos',res['generales']['solo_intervalos']),
            ('Meseta estable',res['generales']['estable']),('Meseta sin confirmar o cambiante',res['generales']['sin_confirmar_o_cambiando']),
            ('Con guante',res['generales']['guante']),('Sin guante',res['generales']['descubierto']),
            ('Varios dedos',res['generales']['varios']),('Tiempos largos',res['largas']['total']),
            ('Con reflejo fijo',pair['fijo']),('Sin reflejo en el par',pair['ninguno'])]
    headers=['Serie','Lecturas','Ancho anterior','Ancho nuevo','Contenían la referencia','Ahora la contienen','Ganadas / perdidas']
    html+=table(headers,[interval_line(label,d) for label,d in labels if d['n']])
    html+=f"""<aside>Se indica la mediana del ancho. Las filas de subgrupos pueden solaparse. En {g['calculados']} de {g['n']} lecturas generales se calculó otro rango. Para el resto se conserva el previo. Las ganancias y pérdidas indican si cambia la inclusión del tiempo de referencia.</aside>
    <p>La pérdida de intervalo bajó de {n(old['perdida'])} a {n(new['perdida'])} en las series generales. El intervalo del 95 % para el cambio fue de {n(g['ic_perdida'][0])} a {n(g['ic_perdida'][1])}. Esta medida penaliza tanto la anchura como dejar fuera el tiempo programado.</p>"""
    html+='<h2>¿Cuándo aparece la advertencia?</h2>'
    html+=table(['Tipo de escena','Lecturas','Avisos entre las lecturas'],[
        [label,d['n'],percent(d['avisos'],d['n'])] for label,d in [('Reflejo fijo en prueba pareada',pair['fijo']),
        ('Sin reflejo en prueba pareada',pair['ninguno']),('Series generales sin reflejo localizado',res['generales']['ninguno']),
        ('Series generales con reflejo fijo',res['generales']['fijo']),('Series generales con reflejo móvil',res['generales']['movil'])] if d['n']])
    html+=f"""<aside>Se grabaron 240 pares simulados. Hubo {pair['ambos']} con lectura en ambas tomas, {pair['solo_limpio']} solo sin reflejo, {pair['solo_reflejo']} solo con reflejo y {pair['ninguna']} sin lectura en ninguna. Una alerta sobre un vídeo limpio es un aviso erróneo, distinto de una medición falsa en un control.</aside>"""
    html+='<h2>¿Pasaron inadvertidos errores con reflejo fijo?</h2>'
    with (root/'evaluacion.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['lote']=='reflejos' and r['brillo']=='fijo']
    failures=[]
    for key,label in [('True','Apareció el aviso'),('False','Sin aviso')]:
        group=[r for r in rows if r['aviso']==key]
        missed=[r for r in group if r['dentro']=='False']
        failures.append([label,percent(len(missed),len(group)),wilson(len(missed),len(group)),
                         sum(r['previo']=='True' for r in missed)])
    html+=table(['Grupo','Rangos que fallaron','Intervalo de Wilson del 95 %','Acertaba el anterior'],failures)
    html+='<p>El aviso identifica un patrón de luz. Su ausencia no garantiza precisión. Después de revisar estos fallos se decidió dejar el rango experimental cerrado por defecto. Los parámetros del modelo y los umbrales se mantuvieron.</p>'
    html+='<h2>¿Dónde se rechazaron más vídeos?</h2>'
    html+='<p>Las dos series generales incluyen el mismo número de recuperaciones en cada tramo del T90 programado. Los tiempos corresponden al relleno y no a la duración de la grabación. Las filas de guantes y dedos agrupan esos mismos vídeos.</p>'
    lines=[]
    strata=[('todas','Ambas generales'),('guante','Con guante'),('descubierto','Sin guante'),
            ('varios','Varios dedos'),('uno','Un dedo')]
    strata.extend((f't{i}',('0,5' if i==0 else str(i))+' a <'+str(i+1)+' s') for i in range(10))
    for k,label in strata:
        a=res['rendimiento'][k]
        lines.append([label,percent(a['lecturas'],a['total']),a['total']-a['lecturas'],
                      a['lecturas']-a['cifras'],a['cifras'],
                      percent(a['aciertos'],a['cifras']) if a['cifras'] else 'Sin cifras'])
    html+=table(['Grupo o T90','Con lectura','Rechazos','Solo intervalo','Con cifra','Cifras en margen'],lines)
    html+='<h2>Intervalos por duración programada</h2>'
    html+=table(headers,[interval_line(('0,5' if i==0 else str(i))+' a <'+str(i+1)+' s',res['generales'][f't{i}']) for i in range(10) if res['generales'][f't{i}']['n']])
    html+='<h2>¿Qué aporta el color?</h2>'
    html+=table(['Variables','Incluyen la referencia','Ancho mediano','Pérdida media'],
        [[label,percent(a['dentro'],a['n']),n(a['mediana'])+' s',n(a['perdida'])] for label,a in
        [('Solo tiempos',res['ablacion']['tiempos']),('Tiempos y calidad',res['ablacion']['calidad']),
         ('Con análisis RGB',res['ablacion']['color']),('Modelo con protección por reflejo',g['modelo'])]])
    html+='<aside>Los modelos con menos variables generan intervalos más anchos que contienen más referencias. El modelo elegido equilibra ambos objetivos. La protección incluye el rango anterior cuando hay aviso.</aside>'
    html+='<h2>Decisión experimental</h2>'
    for name,label in [('rango','Rango adicional'),('alerta','Aviso de posible reflejo fijo')]:
        text='Cumplió los criterios estadísticos.' if checks[name] else 'No cumplió los criterios para incorporarlo a la app.'
        html+=f'<p><strong>{label}</strong> · {text}</p>'
    html+='<p><a href="evaluacion.csv">Resultados por lectura</a> · <a href="evaluacion.json">Datos agregados</a> · <a href="Plan.md">Plan previo</a></p></main></html>'
    return html


if __name__=='__main__':
    root=Path(sys.argv[1])
    (root/'Informe.html').write_text(make(root))
