"""Generar un panel sin conexión desde las mediciones consolidadas."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def n(x,d=1):
    if x is None:
        return '—'
    return f'{x:,.{d}f}'.translate(str.maketrans('.,',',.'))


def chart(title,items):
    top=max(x for _,x in items)
    s=f'<h3>{title}</h3>'
    for label,x in items:
        s+=f'<div class="line"><span>{label}</span><b><i style="width:{100*x/top:.2f}%"></i></b><strong>{n(x,2)} s</strong></div>'
    return s


def render(payload):
    t=payload['training']
    c=payload['cloud']
    r=payload['new']
    a=r['global_stats']
    mac=t['metal']
    gpu=t['cuda']
    local=c['metal-total']
    remote=c['first_total_s']
    group=payload['batch']
    m2,g2=group['metal']['total_s'],group['cuda']['total_s']
    fast='Mac' if m2<g2 else 'Google'
    slow='Google' if fast=='Mac' else 'el Mac'
    gain=max(m2,g2)/min(m2,g2)
    rate=mac['train_s']/gpu['train_s']
    b=chart('Entrenamiento de las 960 redes', [('M5 Max',mac['train_s']),('RTX PRO 6000',gpu['train_s'])])
    b+=chart('Tiempo hasta disponer del resultado', [('Mac local',local),('Google Cloud',remote)])
    if 'repeat_done_s' in c:
        again=c['repeat_total_s']
        b+=chart('Repetición con la misma imagen', [('Mac original',local),('Google, 2.ª vez',again)])
    b+=chart('Trabajo agrupado · Entrega de 1.920 redes', [('Mac local',m2),('Google Cloud',g2)])
    trial=payload['second']
    summary=trial['global_stats']
    ci2=trial['ci95']
    orig=a['original']
    cand=a['candidate']
    inf=payload['inference']
    table=''
    def row(k,z):
        x,y=z['original'],z['candidate']
        return f"""<tr><th>{k}</th><td>{z['valid']}/{z['events']}</td><td>{x['hits']} → {y['hits']}</td><td>{n(x['mae'],3)} → {n(y['mae'],3)}</td><td>{z['fp']}</td></tr>"""
    for k,sub in r['by_time'].items():
        table+=row(k+' s',sub)
    table+=row('Total',a)
    series=''.join(row(k,r['by_form'][i]) for k,i in [('Simple','simple'),('Doble','doble')])
    cases2=row('Total',summary)+''.join(row(k,trial['by_grid'][i]) for k,i in [
        ('Tiempos enteros','fija'),('Tiempos variables','variable')])+''.join(
        row(k,trial['by_form'][i]) for k,i in [('Simple','simple'),('Doble','doble')])
    pct=n(a['valid']*100/a['events'])
    title='El Mac' if fast=='Mac' else 'Google Cloud'
    ci=r['ci95']
    build=sum(v['seconds'] for v in payload['builds'])
    cost=payload['estimate']['list_estimate_usd']
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Capilar 60 · Entrenamiento y contraste</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#eff4f4;color:#153243;font:16px/1.53 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;font-variant-numeric:tabular-nums}}
main{{max-width:1000px;margin:auto;padding:30px 22px 55px}}header,footer{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;color:#496574}}header strong{{color:#006960}}h1{{font-size:clamp(27px,4.4vw,44px);line-height:1.12;letter-spacing:-.035em;margin:38px 0 12px}}
h2{{font-size:24px;margin:0 0 8px;line-height:1.25}}h3{{font-size:16px;margin:22px 0 8px}}p{{max-width:83ch;margin:8px 0 16px}}article{{border:1px solid #dce6e8;background:white;border-radius:18px;padding:clamp(15px,3vw,28px);margin:18px 0}}
.line{{display:grid;align-items:center;grid-template-columns:126px auto 95px;gap:12px;margin:10px 0}}.line strong{{text-align:right}}b,i{{height:16px;border-radius:4px;display:block}}b{{background:#eef3f5}}i{{background:#06796e}}.line+.line i{{background:#525fa2}}
small,footer{{font-size:14px}}small{{display:block;color:#466170;margin:15px 0 0}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.cards div{{padding:17px;background:#e9f5f3;border-radius:10px;font-size:14px}}.cards strong{{display:block;color:#075850;font-size:25px}}
table{{width:100%;border-collapse:collapse;white-space:nowrap}}td,th{{text-align:right;padding:8px 12px;border-bottom:1px solid #e4ecef}}th:first-child{{text-align:left}}thead{{color:#486771;font-size:14px}}.tbl{{overflow:auto}}tfoot{{font-weight:700;color:#035752}}
summary{{cursor:pointer;font-weight:650;color:#006960}}details{{padding:15px 0 0}}@media(max-width:640px){{main{{padding:19px 12px 35px}}.line{{font-size:14px;grid-template-columns:96px auto 79px;gap:6px}}.cards{{grid-template-columns:1fr}}.cards strong{{font-size:22px}}.cards div{{padding:10px 14px}}td,th{{padding:7px 9px;font-size:14px}}}}
</style><main><header><strong>Capilar 60 &nbsp; / &nbsp; Laboratorio</strong><span>17 dic 2026 · Datos simulados</span></header>
<h1>{title} entregó el lote doble en {n(min(m2,g2))} s</h1>
<p>Al agrupar dos rondas de entrenamiento, {slow} tardó un {n(100*(gain-1))} % más. El tiempo de entrega se mide desde la orden hasta disponer de los pesos en el Mac. El lector actual se mantiene porque las dos alternativas perdieron aciertos.</p>
<article><h2>Del cálculo a la entrega</h2>{b}
<small>La Blackwell entrenó las primeras 960 redes {n(rate,2)} veces más rápido. Los gráficos de entrega incluyen la espera y la descarga de resultados en Google. En el Mac incluye el arranque de Python y el guardado local. El lote doble usa dos órdenes de entrenamiento. Google incluye además el segundo ajuste y su descarga. Un ensayo por tamaño y máquina, salvo la repetición de Google.</small>
<details><summary>Preparación previa y prueba de CPU</summary>
<p>Las tres compilaciones en Google duraron {n(build)} s en conjunto. La subida inicial de matrices llevó {n(inf['job']['upload_s'])} s. Se contabilizan aparte porque se pueden reutilizar entre entrenamientos.</p>
<p>125.870 inferencias, cinco procesos. Mac {n(inf['mac']['median_s']['5'],3)} s y Cloud Shell {n(inf['shell']['median_s']['5'],3)} s, medianas de tres rondas. Cloud Run tardó {n(inf['job']['done_s'])} s desde la orden hasta la confirmación de las cinco tareas. Coincidieron los aciertos de las diez variantes.</p>
<p>Estimación orientativa del cómputo y las compilaciones a precio de lista, USD {n(cost,3)}. La factura final depende de los créditos, las cuotas gratuitas, los servicios auxiliares y la conversión aplicada por Google.</p></details></article>
<article><h2>Segunda prueba · 1.920 videos nuevos</h2>
<p>Las primeras 80 manos se reutilizaron para estudiar los errores. El nuevo método de corrección se probó en 96 manos distintas. En la mitad de ellas, los tiempos se desplazaron respecto de los segundos enteros y se cambió el retardo entre zonas.</p>
<div class="cards"><div>Aciertos a menos de 0,50 s<strong>{summary['original']['hits']} → {summary['candidate']['hits']}</strong></div><div>Error medio absoluto<strong>{n(summary['original']['mae'],3)} → {n(summary['candidate']['mae'],3)} s</strong></div><div>Cobertura válida<strong>{n(100*summary['valid']/summary['events'])} %</strong></div></div>
<p>En ambas columnas hubo {summary['fp']} falsos positivos y la misma cobertura. La corrección solo actúa sobre los tiempos que ya había aceptado Capilar 60.</p>
<div class="tbl"><table><thead><tr><th>Grupo</th><th>Válidas</th><th>Aciertos</th><th>Error medio en s</th><th>Falsos</th></tr></thead><tbody>{cases2}</tbody></table></div>
<small>Capilar 60 → corrección. El total incluye controles. Las divisiones por duración y tipo de curva se superponen. El intervalo del 95 % para la diferencia de aciertos va de {n(ci2['hit_pp'][0],2)} a {n(ci2['hit_pp'][1],2)} puntos porcentuales. Para el error medio va de {n(ci2['mae_s'][0],3)} a {n(ci2['mae_s'][1],3)} s.</small></article>
<article><h2>Primera prueba · 1.600 videos nuevos</h2>
<p>1.600 MP4 inéditos de 80 manos simuladas. En 1.440 hay cruce programado y en 160 se prueba la ausencia de cruce. Se conservan las emisiones de Capilar 60, incluida su decisión de esperar.</p>
<div class="cards"><div>Aciertos a menos de 0,50 s<strong>{orig['hits']} → {cand['hits']}</strong></div>
<div>Error medio absoluto<strong>{n(orig['mae'],3)} → {n(cand['mae'],3)} s</strong></div><div>Cobertura válida<strong>{pct} %</strong></div></div>
<p>Se modificaron {a['changed']} cifras. Se mantuvieron {a['fp']} falsos positivos, de los que {a['early']} fueron emisiones antes del cruce. El cambio de reloj conserva el mismo instante de decisión.</p>
<div class="tbl"><table><thead><tr><th>T90</th><th>Válidas</th><th>Aciertos</th><th>Error medio en s</th><th>Falsos</th></tr></thead><tbody>{table}</tbody><tfoot>{series}</tfoot></table></div>
<small>Se compara Capilar 60 → candidato de Google. Una raya indica que no hubo lecturas válidas. Los falsos se cuentan por igual en ambos lectores. La fila total incluye también los controles.</small>
<h3>Incertidumbre del cambio</h3>
<p>Al remuestrear por mano 10.000 veces, el intervalo del 95 % para la diferencia de aciertos fue de {n(ci['hit_pp'][0],2)} a {n(ci['hit_pp'][1],2)} puntos porcentuales entre las mediciones válidas. Para el error medio fue de {n(ci['mae_s'][0],3)} a {n(ci['mae_s'][1],3)} s.</p>
<details><summary>Cómo se eligió el candidato</summary><p>Ocho entradas, dos funciones de pérdida, cuatro inicializaciones, tres anchos y cinco rotaciones. Cada modelo se entrenó durante 64 épocas. La rotación principal eligió el reloj en un grupo separado por mano. Las otras rotaciones midieron estabilidad interna.</p><p>En el desarrollo interno se comparó el primer reloj histórico con su corrección. En los MP4 inéditos se comparó el lector 60 completo con el nuevo reloj en las visitas coincidentes. Los denominadores difieren.</p></details></article>
<footer><span>Simulación de investigación · Sin validación clínica</span><span>El lector de la aplicación se conserva</span></footer></main></html>"""


if __name__=='__main__':
    payload=json.loads((HERE/'Comparacion.json').read_text())
    (HERE/'Comparacion.html').write_text(render(payload))
