"""Comparación ciega al motor. La referencia se usa únicamente en este informe."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import MULTIPLE, load, require
from Research.Cruce12.crear import VARIANTS
from Research.Sesgo13.escenas import strata, plan

EXTRA = {'refresh90', 'refreshZones', 'refreshLongest', 'refreshRuns'}


def verify(a, b):
    """Todo el registro de 2.1.12 debe poder reconstruirse quitando los nuevos campos."""
    k = a['id']
    require(a == {f: x for f, x in b.items() if f not in EXTRA}, 'Cambió la base ' + k)
    require(('seconds' in b) != ('reason' in b), 'Falta resultado ' + k)
    if 'seconds' in b:
        require(0 <= b['lo'] <= b['seconds'] <= b['hi'] < math.inf, 'Intervalo ' + k)
        require(abs(b['end'] - b['onset'] - b['seconds']) < 1e-7, 'Reloj ' + k)
        require(type(b['point']) is bool and b['point'] == (not b['limits']), 'Cifra ' + k)
    if not EXTRA.intersection(b):
        return
    require(EXTRA.issubset(b) and b['point'] and not b['rescued'] and b['state'] == 'estable'
            and b['glareVotes'] < 3 and b.get('localStatus') != 'discrepancia_extrema'
            and not {'luz_compensada', 'cociente_local'}.intersection(b['flags'].split('|')),
            'Uso sin respaldo ' + k)
    m, new = max(.15, .05 * b['seconds']), b['refresh90']
    require(b['crossings'][2][0] < new and b['lo'] <= new <= b['hi']
            and 0 < abs(new - b['seconds']) <= m + 1e-8
            and 2 <= b['refreshZones'] <= 4 and b['refreshRuns'] >= b['refreshZones']
            and 0 < b['refreshLongest'] <= min(1, 3*m) + 1e-8, 'Contraste fuera de rango ' + k)


def visible(value):
    return float(format(value, '.2f'))


def outside(value, target):
    return max(abs(value - target), abs(visible(value) - target)) > max(.15, .05*target)


def record(lab, b):
    fps, release = float(lab['fps']), float(lab['release'])
    start = math.ceil(fps*release) / fps
    require(abs(start-release-(1-float(lab['phase']))/fps) < 1e-7, 'Reloj del vídeo')
    old = b['seconds']
    new = b.get('refresh90', old)
    truth = float(lab['t90']) - (start-release)
    return dict(id=b['id'], operador=lab['operator'], vecinos=lab['scene'] in MULTIPLE,
                estrato=lab['estrato'], referencia=truth, observado=old, alternativa=new,
                revisada='refresh90' in b, salida_anterior=outside(old, truth),
                salida_nueva=outside(new, truth), error_inicio=b['onset']-start,
                error_final_antes=b['end']-release-float(lab['t90']),
                error_final_despues=b['onset']+new-release-float(lab['t90']),
                zonas=b.get('refreshZones'), tramos=b.get('refreshRuns'),
                pausa=b.get('refreshLongest'))


def performance(rows, field):
    vals = [r[field] for r in rows]
    target = [r['referencia'] for r in rows]
    err = [v-t for v, t in zip(vals, target)]
    displayed = [visible(v)-t for v, t in zip(vals, target)]
    bad = [v-t for v, t in zip(vals, target) if outside(v, t)]
    return dict(cifras=len(rows), fuera=len(bad), tardios=sum(e > 0 for e in bad),
                tempranos=sum(e < 0 for e in bad),
                sesgo=mean(err) if err else None, mae=mean(map(abs, err)) if err else None,
                sesgo_visible=mean(displayed) if err else None,
                mae_visible=mean(map(abs, displayed)) if err else None,
                mediana_absoluta=median(map(abs, err)) if err else None,
                maximo_absoluto=max(map(abs, err), default=None))


def compare(rows, bootstrap=False):
    differences = [abs(x['alternativa']-x['referencia']) - abs(x['observado']-x['referencia'])
                   for x in rows]
    result = dict(antes=performance(rows, 'observado'), despues=performance(rows, 'alternativa'),
                  revisadas=sum(x['revisada'] for x in rows), mejora=sum(d < 0 for d in differences),
                  empeora=sum(d > 0 for d in differences),
                  entran=sum(x['salida_anterior'] and not x['salida_nueva'] for x in rows),
                  salen=sum(not x['salida_anterior'] and x['salida_nueva'] for x in rows))
    if bootstrap and len(rows) >= 2:
        # Descriptivo, por calidad. Una sola fila por escena, nunca copias agrupadas.
        rng = random.Random(640129)
        n = len(rows)
        changes = sorted(sum(rng.choices(differences, k=n))/n for _ in range(5000))
        result['delta_mae_ic95_exploratorio'] = [changes[125], changes[4874]]
    return result


def analyze(labels, before, after):
    require(labels.keys() == before.keys() == after.keys(), 'ID incompatible')
    rows, fp, cut = [], [], []
    covered = reads = cuts = controls = 0
    for k, lab in labels.items():
        a, b = before[k], after[k]
        verify(a, b)
        control = lab['registro'] == 'control'
        require(control == (lab['expected'] == '0') == (not lab['t90']), 'Etiqueta ' + k)
        if control:
            controls += 1
            if 'seconds' in b:
                fp.append(dict(id=k, tipo=lab['scene'], cifra=b['point'],
                               aviso_rgb=b.get('glareVotes', 0) >= 3, revisada='refresh90' in b))
        elif lab['registro'] == 'corte':
            cuts += 1
            if 'seconds' in b:
                cut.append(dict(id=k, cifra=b['point'], revisada='refresh90' in b))
        elif 'seconds' in b:
            reads += 1
            r = record(lab, b)
            covered += b['lo'] <= r['referencia'] <= b['hi']
            if b['point']:
                rows.append(r)
    groups = dict(general=lambda v: v['estrato'] == 'general',
                  lateral=lambda v: v['estrato'] == 'lateral', varios=lambda v: v['vecinos'],
                  uno=lambda v: not v['vecinos'], guante=lambda v: v['operador'] != 'sin_guante',
                  sin_guante=lambda v: v['operador'] == 'sin_guante',
                  lentas=lambda v: v['referencia'] >= 5, rapidas=lambda v: v['referencia'] < 5,
                  con_alternativa=lambda v: v['revisada'])
    return dict(completas=len(labels)-controls-cuts, lecturas=reads, solo_intervalos=reads-len(rows),
                bandas_incluyen=covered, controles=controls, fp=fp, cortes=cuts, lecturas_cortes=cut,
                todas=compare(rows, True), grupos={g: compare([v for v in rows if f(v)])
                                                    for g, f in groups.items()}, casos=rows)


def run(root, name, version='candidato'):
    require(version in ('candidato', 'protegido'), 'Versión')
    partial = version == 'protegido' and name != 'cierre'
    require(name != 'cierre' or version == 'protegido', 'El cierre se reserva a la entrega')
    paths = [root/sub/(q+ext) for q in VARIANTS for sub, ext in
             (('build', '.csv'), ('ref', '.jsonl'), (version, '.jsonl'))]
    hashes = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    labels = load(paths[0])
    require(Counter(x['estrato'] for x in labels.values()) == strata(name), 'Estratos')
    for task in plan(name):
        lab = labels['%04d' % task[1]]
        require((lab['estrato'], int(lab['seed']), lab['registro'], lab['scene'],
                 lab['operator']) == task[2:7], 'Diseño modificado')
        if task[10] is not None:
            require(abs(float(lab['t90'])-task[10]) < 1e-9, 'Duración')
    reports = {}
    for i, q in enumerate(VARIANTS):
        label, original, candidate = paths[3*i:3*i+3]
        require(load(label) == labels, 'Referencias distintas')
        before, after = load(original), load(candidate)
        if partial:
            expected = {k for k, entry in before.items() if entry.get('point')}
            require(after.keys() == expected, 'Faltan cifras recalculadas ' + q)
            # Las bandas y rechazos no son alcanzables por la única línea
            # modificada. Se heredan de la comprobación completa anterior.
            prior = root/'candidato'/(q+'.jsonl')
            hashes[str(prior.relative_to(root))] = hashlib.sha256(prior.read_bytes()).hexdigest()
            full = load(prior)
            require(full.keys() == before.keys(), 'Falta la comparación original')
            for k in before:
                verify(before[k], full[k])
            after = {**before, **after}
        reports[q] = analyze(labels, before, after)
    original = reports['original']['todas']
    checks = dict(mismos_resultados_base=True,
                  cero_errores_nuevos=all(v['todas']['salen'] == 0 for v in reports.values()),
                  cero_revisiones_en_controles_y_cortes=not any(x['revisada'] for v in reports.values()
                      for x in v['fp']+v['lecturas_cortes']),
                  menor_sesgo_original=abs(original['despues']['sesgo']) < abs(original['antes']['sesgo']),
                  menor_mae_original=original['despues']['mae'] < original['antes']['mae'],
                  mae_copias=all(reports[q]['todas']['despues']['mae'] <=
                                 reports[q]['todas']['antes']['mae'] for q in VARIANTS[1:]))
    result = dict(serie=name, sha256=hashes, calidades=reports, criterios=checks,
                  cumple=all(checks.values()))
    dest = root/'resultados'
    dest.mkdir(exist_ok=True)
    if version == 'protegido':
        result['reejecucion'] = 'todas_las_cifras' if partial else 'todos_los_archivos'
    output = name + ('-protegido' if partial else '')
    (dest/(output+'.json')).write_text(json.dumps(result, sort_keys=True, indent=2,
                                               ensure_ascii=False, allow_nan=False)+'\n')
    for q, v in reports.items():
        r = v['todas']
        print(name, q, v['lecturas'], r['antes']['cifras'], r['revisadas'],
              'FP', len(v['fp']), 'errores',r['antes']['fuera'],r['despues']['fuera'],
              'nuevos', r['salen'], 'EAM', r['antes']['mae'], r['despues']['mae'])
    print(checks)
    return result


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(), sys.argv[2], *sys.argv[3:])
