"""Informe local y autocontenido con enlaces a los resultados de ingeniería."""
import json
from pathlib import Path
from html import escape
import sys


def num(x,k=2):
    return f'{x:.{k}f}'.replace('.',',') if x is not None else '—'


def pct(a,b):
    return f'{a}/{b} ({num(a*100/b,1)} %)' if b else '—'


def interval(a):
    if a['ic95'] is None:return '—'
    return ' a '.join(num(100*x,1)+' %' for x in a['ic95'])


def table(headers,lines):
    head=''.join('<th>'+escape(str(v))+'</th>' for v in headers)
    body=''.join('<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in line)+'</tr>' for line in lines)
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def make(root):
    def read(name):return json.loads((root/(name+'.json')).read_text())
    data=read('confirmacion')
    first=read('evaluacion')
    old=read('ajuste')['diagnostico']
    safety=read('luz')
    decision=data['decision']
    d=data['resultados']
    g=d['generales']
    mode=decision['modo']
    comparison=data['comparacion_larga']['ambas_largas']['nuevas']
    active={'principal':'Se incorporan los cruces que superaron la prueba.',
            'comparacion':'La app conserva las cifras principales. Permite consultar determinados cruces de 5 a 10 s como comparación experimental.',
            'externo':'El candidato no superó las condiciones para presentarlo. La app mantiene las cifras anteriores.'}[mode]
    h=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Capilar 2.1.16 · Cobertura de cifras</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142f3d;font:16px/1.5 -apple-system,system-ui,sans-serif;background:#f4f7f8}
main{width:min(1120px,100% - 32px);margin:42px auto 64px}header{font-size:12px;letter-spacing:2px;font-weight:680;color:#06756a}
h1{font-size:clamp(29px,4vw,44px);line-height:1.08;letter-spacing:-.04em;margin:12px 0 19px}
h2{margin:32px 0 10px;font-size:22px;line-height:1.23;letter-spacing:-.02em}
p{max-width:91ch;margin:10px 0}aside{font-size:14px;margin:13px 0;color:#425e6b}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:13px;margin:22px 0}
.cards div,.scroll{border:1px solid #d9e5e5;background:white;border-radius:13px;overflow:auto}
.cards div{padding:18px;font-size:15px;font-weight:550}.cards b{display:block;font-size:28px;color:#006d65}
small{display:block;font-size:13px;line-height:1.35;font-weight:400;color:#4e6874}
table{font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse;font-size:14px}
td,th{padding:11px 14px;text-align:right;border-bottom:1px solid #e6eded;white-space:nowrap}
td:first-child,th:first-child{text-align:left;white-space:normal;min-width:148px}
th{background:#e4eeee;color:#274b54;font-weight:640}tbody tr:last-child td{border:none}tr:hover{background:#f3fafa}
.note{border-left:4px solid #ac6d27;background:#fff2de;padding:13px 17px;color:#653f16}
a{color:#00665c}footer{font-size:14px;line-height:2;padding:22px 0}
@media(max-width:680px){.cards{grid-template-columns:1fr}.cards div{padding:12px 15px}main{margin-top:24px}}
@media print{body{background:#fff}main{width:100%}table{font-size:10px}th,td{padding:5px}tr{break-inside:avoid}}
</style><main><header>CAPILAR · 2.1.16 · INVESTIGACIÓN</header><h1>¿Cuándo puede dar una cifra?</h1>
<p>El reloj se inicia al retirarse el dedo que presiona. El cruce es el instante en que el color alcanza el 90 % del retorno estimado. La prueba revisa si conviene mostrar ese tiempo además del intervalo.</p>''']
    def card(label,value,note):
        return '<div>'+label+'<b>'+value+'</b><small>'+note+'</small></div>'
    h.append('<div class="cards">'+card('Cifras en la muestra inicial','24 de 960','Otras 308 tomas dieron solo un intervalo.')+
        card('Cifras en cinco series nuevas',pct(g['despues']['n'],g['completos']),'Mismo diseño general, con semillas independientes.')+
        card('Propuestas en series lentas',str(data['propuestas']['ambas_largas']['nuevas']['n']),
             'Propuestas del modelo antes de comprobar los criterios.')+'</div>')
    h.append('<p class="note"><b>'+active+'</b> Todos los vídeos del informe son simulados. Los resultados no establecen precisión clínica ni superioridad frente a personas.</p>')
    h.append('<h2>¿Qué pasó con los 960 vídeos originales?</h2>')
    h.append(table(['Resultado inicial','Vídeos','Porcentaje','Dentro del margen'],[
        ['Cifra e intervalo',24,'2,5 %','18 de 24'],['Solo intervalo',308,'32,1 %','120 de 308 cruces internos'],
        ['Rechazo',628,'65,4 %','Sin medición']]))
    h.append('<p>Entre los intervalos, 183 mostraban meseta estable, 99 no la confirmaban y 26 seguían cambiando. En 246 discrepaban el cruce y el ajuste. En 87 se repetía el color. Las causas pueden coincidir. Cuando la discrepancia era el único freno, apenas 33 de 83 cruces acertaban.</p>')
    h.append('<details><summary>Ver los motivos de los 628 rechazos</summary>'+table(['Motivo del motor','Vídeos'],list(old['rechazos'].items()))+'</details>')
    h.append('<h2>Resultados que muestra la aplicación</h2>')
    def result(title,r):
        a,b=r['antes'],r['despues']
        return [title,pct(r['lecturas'],r['completos']),a['n'],b['n'],r['lecturas']-b['n'],
                pct(b['aciertos'],b['n']),num(b['eam'],3),pct(r['control']['lecturas'],r['control']['n'])]
    h.append(table(['Serie','Con lectura','Cifras antes','Ahora','Solo intervalo','Cifras en margen','Error medio (s)','FP / controles'],
        [result(t,d[k]) for t,k in [('Inicial de desarrollo','historico'),('Generales nuevas','generales'),('De 5 a 10 s','ambas_largas'),
                                   ('Cámara estable','guia'),('Generales con guante','guante'),('Sin guante','sin_guante'),('Varios dedos','varios')]]))
    h.append('<aside>El margen es el mayor entre 0,15 s y el 5 % del tiempo de referencia. Se exige cumplirlo a precisión interna y a centésimas. El error medio absoluto usa la cifra visible. Se cuenta como falso positivo (FP) cualquier lectura en un control. Los grupos de guantes y dedos se superponen.</aside>')
    h.append('<h2>Propuestas que se pusieron a prueba</h2>')
    h.append('<p>Una vía revisa la discrepancia con el ajuste. La otra comprueba los cuadros con color repetido. Se conserva el dedo elegido, la retirada y el T90 observado. La tabla incluye las propuestas anteriores a decidir si se mostrarían.</p>')
    titles=[('Generales, primera etapa','generales_iniciales'),('Generales, confirmación','generales_confirmacion'),
        ('Lentas, primera etapa','largas'),('Lentas, confirmación','lenta'),('Cámara estable','guia')]
    lines=[]
    for label,k in titles:
        q=data['propuestas'][k];b=q['nuevas']
        lines.append([label,q['antes']['n'],q['despues']['n'],pct(b['aciertos'],b['n']),interval(b),
                  num(q['antes']['eam'],3),num(q['despues']['eam'],3)])
    h.append(table(['Grupo','Cifras previas','Si se aceptaran','Nuevas en margen','IC exacto del 95 %','Error antes (s)','Error después (s)'],lines))
    h.append(table(['Vía','Nuevas en margen','IC exacto del 95 %','Fallos con veto','Se replicó'],[
        [label,pct(a['aciertos'],a['n']),interval(a),a['vetos'],'Sí' if a['replicada'] else 'No']
        for label,a in [('Desacuerdo con ajuste',decision['vias']['cruce_y_ajuste']),('Color repetido',decision['vias']['color_repetido'])]]))
    h.append('<aside>Los intervalos exactos reflejan el pequeño número de propuestas dentro de la simulación. La cámara estable se evalúa aparte. Los casos con un error adicional vetan su vía. La precisión en margen y el error medio dependen de qué casos alcanzan una cifra.</aside>')
    h.append('<p>La primera evaluación '+('cumplió' if first['decision']['autorizar'] else 'no cumplió')+' el plan original. La confirmación se definió después de conocer resultados parciales y mantuvo los pesos y los cortes. '+active+'</p>')
    if mode=='comparacion':
        slow=data['comparacion_larga']['ambas_largas']
        h.append('<p>En las dos series lentas, la aplicación mostró una cifra principal en '+pct(slow['antes']['n'],slow['completos'])+
                 ' de las recuperaciones. Al contar también los cruces que se pueden consultar en el panel se llega a '+
                 pct(slow['despues']['n'],slow['completos'])+'. Quedaron dentro del margen '+pct(comparison['aciertos'],comparison['n'])+
                 ' de los cruces adicionales. La muestra es pequeña. El intervalo exacto del 95 % para esa proporción va de '+
                 interval(comparison)+'.</p>')
    h.append('<h2>Controles y grabaciones interrumpidas</h2>')
    lines=[]
    for t,k in [('Generales','generales'),('Tiempos lentos','ambas_largas'),('Cámara estable','guia')]:
        b=d[k]['control'];c=d[k]['corte']
        lines.append([t,pct(b['lecturas'],b['n']),b['puntuales_antes'],b['puntuales_despues'],pct(c['puntuales_despues'],c['n'])])
    h.append(table(['Grupo','FP / controles','FP con cifra antes','Ahora','Cifras en cortes'],lines))
    a=safety['series']['destellos']
    h.append(f"""<p>Un destello generó una cifra falsa de 2,06 s en ambas versiones. En la prueba específica de luz hubo {a['lecturas_falsas']} lecturas en {a['controles']} controles, {a['cifras_falsas']} con cifra. En los cinco lotes posteriores al primer destello, ninguna cifra activó los dos avisos a la vez. Por eso no se pudo comprobar si conviene retirar las cifras con doble aviso.</p>""")
    h.append('<h2>¿Cuánto ayuda seguir grabando?</h2>')
    h.append('<p>Se compararon tres recortes de las mismas 64 recuperaciones rápidas de 0,78 a 1,55 s. Se verificaron los píxeles de cada cuadro compartido. La cámara miraba un pulpejo con un operador sin guante.</p>')
    h.append(table(['Grabación','Con lectura','Solo intervalo','Cifras','En margen'],[
        [label,pct(d[k]['lecturas'],64),d[k]['lecturas']-d[k]['despues']['n'],d[k]['despues']['n'],d[k]['despues']['aciertos']]
        for label,k in [('1,8 s después','breve_rapidas'),('15 s después','prolongada_rapidas'),('1,5 s antes y 15 s después','reposo_rapidas')]]))
    h.append('<aside>Hubo además 32 maniobras que terminaban después del recorte breve y 24 controles por recorte. Uno de los controles con reposo produjo un intervalo falso. Las tres versiones de una escena no son independientes.</aside>')
    h.append('<h2>Resultados por duración del relleno</h2><p>Se agrupan los vídeos por el T90 programado. Las cinco series generales tienen 240 recuperaciones por tramo.</p>')
    h.append(table(['Tiempo','Con lectura','Cifras','Cifras en margen','Error absoluto (s)'],[
        [('0,5' if i==0 else str(i))+' a menos de '+str(i+1)+' s',pct(a['lecturas'],a['completos']),
         pct(a['despues']['n'],a['completos']),pct(a['despues']['aciertos'],a['despues']['n']),num(a['despues']['eam'],3)]
        for i in range(10) for a in [d[f't{i}']]]))
    h.append('<footer>'+' · '.join(f'<a href="{k}">{v}</a>' for k,v in [('confirmacion.csv','Datos por vídeo'),('confirmacion.json','Cálculos'),('evaluacion.json','Primera evaluación'),('Plan.md','Plan previo'),('Replica.md','Confirmación'),('Luz.md','Doble aviso'),('luz.json','Prueba de luz')])+'</footer></main></html>')
    return ''.join(h)


if __name__=='__main__':
    target=Path(sys.argv[1])
    (target/'Informe.html').write_text(make(target))
