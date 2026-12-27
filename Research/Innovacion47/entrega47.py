"""Tablas, visor y respaldo de los parámetros. Fuera de Git salvo el resumen."""
import csv,json,shutil,zipfile
from hashlib import sha256
from banco47 import ROOT,OUT,HERE
from examen47 import ARMS,check
from resumen47 import scores
from replica47 import REPLICA

def load(path):
    return json.loads(path.read_text())

def audit(rows,path):
    records = load(path)
    summary = {}
    for k in ('47','47B'):
        a = [v for v in records if v['arm']==k]
        assert {v['key'] for v in a}=={r['key'] for r in rows if r['predictions'][k]['value']}
        summary[k] = dict(n=len(a),cut=sum(v['cut'] for v in a),trace=sum(v['history'] for v in a),
                     correct=sum(v['site']['correct'] for v in a),neighbor=sum(v['site']['neighbor'] for v in a),
                     altered=sum(v['tail'] is not None for v in a),tail=sum(bool(v['tail']) for v in a))
    return summary

def figures():
    result = dict(conjunto_corto=load(ROOT/'conjunto_corto.json'),ventana=load(ROOT/'practica.json'),replica_corta=load(ROOT/'corto_resultado.json'),
                  mapa=load(ROOT/'mapa/resumen.json'),plazo=load(ROOT/'plazo/resumen.json'))
    result.update(load(ROOT/'resumen.json'))
    result['replica'] = load(REPLICA/'resumen.json')
    result['intervencion'] = load(ROOT/'intervencion/resumen.json')
    allrows = []
    for k in ('examen','reflejo','replica'):
        d = load(ROOT/k/'resultados.json')
        result[k]['audit'] = audit(d,ROOT/k/'auditoria.json')
        result[k]['falsos'] = {arm:[dict(mano=r['seed'],grupo=r['group'],antes_de_cruzar=v['early'],
                  segundo=v['value']['at'],via=v['value']['branch'],guante=r['glove'],
                  nivel=r['level']) for r in d if (v:=r['predictions'][arm])['fp']] for arm in ('46','47','47B')}
        for r in d:
            r['bank47'] = k
        allrows.extend(d)
    assert len(allrows)==len(set(v['key'] for v in allrows))==1344
    result['conjunto_descriptivo'] = {k:v for k,v in scores(allrows).items() if k in ('summary','differences','ablation')}
    result['leyenda'] = dict(
       summary='n videos, yes cruces, ok emitidos tras el cruce, fp incluye early (prematuros), hits error <0,50 s, latency mediana de espera. windows muestra mediciones y aciertos con espera menor que el límite.',
       quality='Color. MAE y CRPS en orden persistencia, recta, edad, red. coverage es la fracción dentro de la banda nominal del 90 %.',
       separation='AUC y orden en parejas para avance, cruce, recuperación estimada y reanudación.',
       advance='Réplica. MAE en puntos porcentuales y Brier en orden cero, reloj, señal. IC de señal menos cero y menos reloj para MAE, luego Brier. antes incluye los negativos.',
       intervencion='Fracción en banda, ancho medio, CRPS. Cada cifra promedia primero dentro de cada video.',
       differences='Contraste frente a 46. El intervalo de la diferencia de MAE solo usa casos comunes. En ablation se compara 47 con la versión sin comprobación.')
    (HERE/'datos').mkdir(exist_ok=True)
    path = HERE/'datos/Resultados47.json'
    path.write_text(json.dumps(result,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
    shutil.copyfile(path,OUT/path.name)
    return allrows

def tables(rows):
    with (OUT/'Mediciones.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        names = ['banco','mano','video','grupo','guante','dedos','fps','retirada_s','T90_simulado_s']
        features = ['T90_s','emision_s','error_absoluto_s','demora_s','clasificacion','via']
        writer.writerow(names+[arm+'_'+tag for arm in ARMS for tag in features])
        for r in rows:
            line = [r['bank47'],r['seed'],r['key'],r['group'],r['glove'],r['n'],r['fps'],r['start'],r['T']]
            for arm in ARMS:
                a = r['predictions'][arm]
                v = a['value'] or {}
                status = ('prematuro' if a['early'] else 'falso positivo' if a['fp'] else 'acierto <0,50 s'
                          if a['hit'] else 'error ≥0,50 s' if a['ok'] else 'abstención')
                line.extend([v.get('t90'),v.get('at'),a['error'],a['late'],status,v.get('clock47',v.get('branch'))])
            writer.writerow(line)
    with (OUT/'Pronosticos.csv').open('w',newline='',encoding='utf-8-sig') as f:
        from banco47 import curve
        writer = csv.writer(f)
        writer.writerow(['mano','video','emision_s','plazo_s','avance_previsto_pp','avance_reloj_pp',
           'avance_simulado_pp','p_cruce','p_reloj','cruce_simulado','cambio_contacto_previsto','cambio_contacto_observado'])
        for r in rows:
            if r['bank47']!='replica':
                continue
            path = r['key']+'.json'
            visits = {v['at']:v for v in load(REPLICA/'trazas'/path)}
            t90 = r['start']+r['T'] if r['T'] is not None else float('inf')
            for v in load(REPLICA/'avance'/path):
                t = v['at']
                for h,z in v['future'].items():
                    due = z['due']
                    if due>=40.:
                        continue
                    change = 100.*float(curve(t-r['start'],r)-curve(due-r['start'],r))
                    y = visits[t]['future'][h]['change'][0]
                    actual = visits[due]['verified'][h]['actual'][0] if due in visits else None
                    writer.writerow([r['seed'],r['key'],t,h,*z['points'],change,*z['crossing'],int(t<t90<=due),y,actual])

def pack(path,files):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as out:
        for file,rel in files:
            out.write(file,rel)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist())==len(files)
    print(path.name,len(files),path.stat().st_size)

def run():
    check()
    OUT.mkdir(parents=True,exist_ok=True)
    tables(figures())
    for name in ('README.md','Plan.md','Criterio.md'):
        shutil.copyfile(HERE/name,OUT/name)
    (OUT/'README.md').write_text((HERE/'README.md').read_text().replace(
             '(datos/Resultados47.json)','(Resultados47.json)'))
    files = [OUT/k for k in ('Explorar.html','README.md','Plan.md','Criterio.md','Resultados47.json','Ventana.csv','Replica.csv','Mediciones.csv','Pronosticos.csv')]
    clips = sorted((OUT/'clips').glob('*.mp4'))
    assert len(clips)==7 and all(f.name in files[0].read_text() for f in clips)
    pack(OUT.with_suffix('.zip'),[(p,'Capilar-47/'+str(p.relative_to(OUT))) for p in files+clips])
    params = []
    for key in ('pesos','escalas','fases','avance','corto'):
        stamp = HERE/(key+'.sha256')
        params.append((stamp,'huellas/'+stamp.name))
        for line in stamp.read_text().splitlines():
            digest,file = line.split()
            p = ROOT/file
            assert sha256(p.read_bytes()).hexdigest()==digest
            params.append((p,'build/r47/'+file))
    pack(OUT.parent/'Capilar-47-pesos.zip',params)

if __name__=='__main__':
    run()
