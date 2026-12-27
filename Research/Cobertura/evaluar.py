"""Emparejar por ID las salidas ya cerradas. No se comunica con el motor."""
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
import sys

ROUTES = {'retirada_gradual', 'eje_local', 'espectro_local', 'luz_verificada'}
MULTIPLE = {'doble_campo', 'tres_dedos', 'dedo_derecha', 'vecino'}


def require(value, msg):
    if not value:
        raise ValueError(msg)


def load(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream) if path.suffix == '.csv' else map(json.loads, stream))
    require(len(rows) == len({a['id'] for a in rows}), f'ID duplicado en {path}')
    return {a['id']: a for a in rows}


def matched(root, name):
    files = [root/'build'/(name+'.csv')] + [root/d/(name+'.jsonl') for d in ('antes','final')]
    labels, before, after = map(load, files)
    require(labels.keys() == before.keys() == after.keys(), 'Faltan vídeos o predicciones')
    scale = {'ensayo':1, 'prueba':4}[name]
    require(Counter(x['registro'] for x in labels.values()) ==
            dict(completo=120*scale, control=180*scale, corte=20*scale), 'Tamaño del lote')
    require(len({a['seed'] for a in labels.values()}) == len(labels), 'Semillas repetidas')
    rows = []
    for k, label in labels.items():
        a, b = before[k], after[k]
        control = label['registro'] == 'control'
        require(control == (label['expected']=='0' and not label['t90']), 'Etiqueta '+k)
        hz, release = float(label['fps']), float(label['release'])
        onset = math.ceil(release*hz)/hz
        require(abs(onset-release-(1-float(label['phase']))/hz)<1e-9, 'Fase '+k)
        target = None if control else float(label['t90'])-(onset-release)
        for version, r in enumerate([a, b]):
            hit = 'seconds' in r
            require(hit != ('reason' in r), 'Salida incompleta '+k)
            if hit:
                require(0 <= r['lo'] <= r['seconds'] <= r['hi'] < math.inf, 'Rango '+k)
                require(abs(r['end']-r['onset']-r['seconds'])<1e-7, 'Reloj '+k)
                if version:
                    require(isinstance(r['limits'],list) and r['point'] == (not r['limits']),
                            'Motivos de intervalo '+k)
        if 'seconds' in a:
            # Incluye toda la trayectoria, el reloj, las bandas y los motores secundarios.
            require(a == {q:v for q,v in b.items() if q!='limits'}, 'Lectura anterior alterada '+k)
        elif 'seconds' in b:
            require(not b['point'] and b['context']!='cruce_confirmado' and
                    len(ROUTES.intersection(b['limits']))==1, 'Alta sin comprobación '+k)
        rows.append((label,target,onset,a,b))
    return rows, [hashlib.sha256(path.read_bytes()).hexdigest() for path in files]


def mean_abs(values):
    return mean(map(abs, values)) if values else None


def metrics(rows, idx):
    valid = [x for x in rows if 'seconds' in x[idx]]
    points = [x for x in valid if x[idx]['point']]
    intervals = [x for x in valid if not x[idx]['point']]
    result = dict(total=len(rows), lecturas=len(valid), cifras=len(points),
                  solo_intervalos=len(intervals), rechazos=len(rows)-len(valid))
    if not rows or rows[0][1] is None:
        return result
    def errors(group):
        return [x[idx]['seconds']-x[1] for x in group]
    def hits(group):
        return sum(x[idx]['lo']<=x[1]<=x[idx]['hi'] for x in group)
    def precise(group):
        return sum(abs(x[idx]['seconds']-x[1])<=max(.15,.05*x[1]) for x in group)
    # La app muestra centésimas. Conservar también la precisión interna.
    shown = [float(format(x[idx]['seconds'],'.2f'))-x[1] for x in points]
    err = errors(valid)
    return dict(result, mae_cruce=mean_abs(err), sesgo_cruce=mean(err) if err else None,
                en_margen=precise(valid), mae_cifras=mean_abs(errors(points)),
                mae_cifras_visibles=mean_abs(shown), cifras_en_margen=precise(points),
                bandas_incluyen=hits(valid),
                solo_intervalos_incluyen=hits(intervals), mae_inicio=mean_abs(
                    [x[idx]['onset']-x[2] for x in valid]),
                ancho_medio=mean([x[idx]['hi']-x[idx]['lo'] for x in valid]) if valid else None)


def compare(rows):
    return dict(antes=metrics(rows,3), despues=metrics(rows,4))


def center_distance(label, prediction):
    """Diagnóstico posterior. Distancia máxima al eje nominal en radios de la falange.
    Se descuenta el movimiento de la mano en el generador de 162 × 288.
    Incluye el desplazamiento subpíxel de cámara y el desfase de la región.
    """
    def distance(frame):
        t, x, y, _, _ = frame
        motion = 1-math.exp(-1.5*max(0,t-float(label['release'])))
        dx = x*162-float(label['x'])-motion*float(label['speed'])
        dy = y*288-float(label['y'])-motion*float(label['speedY'])
        return math.hypot(dx,dy)/float(label['r'])
    return round(max(map(distance, prediction['coords'])), 9)


def evaluate(root, name):
    rows, hashes = matched(root, name)
    groups = {tag:[x for x in rows if x[0]['registro']==tag]
              for tag in ('completo','control','corte')}
    complete = groups['completo']
    groups.update({
        'compartidas':[x for x in complete if 'seconds' in x[3]],
        'nuevas':[x for x in complete if 'seconds' not in x[3] and 'seconds' in x[4]],
        'guante':[x for x in complete if x[0]['operator']!='sin_guante'],
        'sin_guante':[x for x in complete if x[0]['operator']=='sin_guante'],
        'varios':[x for x in complete if x[0]['scene'] in MULTIPLE],
        'uno':[x for x in complete if x[0]['scene'] not in MULTIPLE],
        'alta':[x for x in complete if x[0]['calidad']=='alta'],
        'habitual':[x for x in complete if x[0]['calidad']=='habitual'],
        'menos_2':[x for x in complete if x[1]<2],
        'de_2_a_5':[x for x in complete if 2<=x[1]<5],
        'desde_5':[x for x in complete if x[1]>=5],
    })
    stats = {group:compare(sub) for group,sub in groups.items()}
    gains = [dict(id=l['id'], grupo=l['registro'], escena=l['scene'], operador=l['operator'],
                  motivos=b['limits'], error=b['seconds']-t if t is not None else None,
                  inicio=b['onset']-onset, incluye=b['lo']<=t<=b['hi'] if t is not None else None,
                  ancho=b['hi']-b['lo'], distancia_radios=center_distance(l,b))
             for l,t,onset,a,b in rows
             if 'seconds' not in a and 'seconds' in b]
    fp = [x[0]['id'] for x in groups['control'] if 'seconds' in x[4] and 'seconds' not in x[3]]
    cuts = [x[0]['id'] for x in groups['corte'] if x[4].get('point') and not x[3].get('point')]
    a,b = stats['completo']['antes'],stats['completo']['despues']
    gates = dict(aumenta_cobertura=b['lecturas']>a['lecturas'], sin_nuevos_fp=not fp,
                 sin_nuevas_cifras_en_cortes=not cuts,
                 mantiene_cruce=b['mae_cruce']<=a['mae_cruce'],
                 mantiene_cifras=b['mae_cifras'] is not None and b['mae_cifras']<=a['mae_cifras'] and
                 b['mae_cifras_visibles']<=a['mae_cifras_visibles'])
    controls = [dict(id=l['id'],escena=l['scene'],distancia_radios=center_distance(l,b),
                     cifra=b['point'],anterior='seconds' in a,estado=b['state'])
                for l,_,_,a,b in groups['control'] if 'seconds' in b]
    distance = max((center_distance(l,b) for l,_,_,a,b in complete if 'seconds' in b),default=None)
    return dict(sha256=hashes, grupos=stats, altas=gains, nuevos_fp=fp, pruebas=gates,
                controles_con_lectura=controls, distancia_maxima_completos_radios=distance,
                cumple=all(gates.values()))


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    out = root/'resultados'
    out.mkdir(exist_ok=True)
    seeds = set()
    for name in ('ensayo','prueba'):
        current = {x['seed'] for x in load(root/'build'/(name+'.csv')).values()}
        require(not current.intersection(seeds),'Semilla compartida entre grupos')
        seeds.update(current)
        report = evaluate(root,name)
        (out/(name+'.json')).write_text(json.dumps(report,ensure_ascii=False,
            sort_keys=True,indent=2,allow_nan=False)+'\n')
        print(name, report['grupos']['completo'],report['pruebas'])
    if not report['cumple']:
        sys.exit('No promover el candidato. Revisar el informe y reservar otra prueba.')
