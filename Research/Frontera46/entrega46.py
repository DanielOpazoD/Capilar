"""Tabla por MP4 y carpeta portátil. No incluye ninguna respuesta del observador."""
from pathlib import Path
import csv,json,shutil,zipfile
from banco46 import OUT,ROOT,HERE,SERIES
from analizar46 import ARMS

def export():
    for k in ('README.md','Evidencia.md','Plan.md'):
        shutil.copyfile(HERE/k,OUT/k)
    (OUT/'datos').mkdir(exist_ok=True)
    shutil.copyfile(HERE/'datos/Resultados46.json',OUT/'datos/Resultados46.json')
    with (OUT/'Mediciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['serie','mano','video','grupo','guante','dedos','motor','t90_real_s',
                         't90_estimado_s','confirma_video_s','demora_s','error_absoluto_s','confirmado_tras_cruce',
                         'falso_positivo','prematuro','acierto_05','acierto_05_demora_menor_5',
                         'pronostico_red_s','emitido_video_s'])
        for name in SERIES:
            rows = json.loads((ROOT/name/'lecturas.json').read_text())
            for r in rows:
                guess = r['forecast']['first'] or {}
                for k in ARMS:
                    p = r['predictions'][k]
                    e = p['value'] or {}
                    writer.writerow([name,r['seed'],r['key'],r['group'],r['glove'],r['n'],k,r['T'],
                        e.get('t90'),e.get('at'),p['late'],p['error'],p['ok'],p['fp'],p['early'],p['hit'],
                        p['hit'] and p['late']<5.,guess.get('prediction'),guess.get('at')])
    out = OUT.parent/'Capilar-46.zip'
    files = [OUT/s for s in ('Explorar.html','Prueba-humana.html','README.md','Evidencia.md',
                              'Plan.md','datos/Resultados46.json','Mediciones.csv')]
    for folder,n in [('estimulos',30),('pares',6)]:
        entries = sorted((OUT/folder).glob('*.mp4'))
        assert len(entries)==n
        files.extend(entries)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f,f.relative_to(OUT.parent))
    with zipfile.ZipFile(out) as z:
        assert len(z.namelist())==43 and z.testzip() is None
    print('Paquete verificado',out.name,out.stat().st_size)

if __name__=='__main__':
    export()
