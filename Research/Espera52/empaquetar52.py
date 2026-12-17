"""Auditar las tablas y crear un paquete de inferencia, sin las cachés del banco."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZIP_DEFLATED
import csv,json,shutil
from banco52 import HERE,ROOT,OUT,BANK
from examen52 import sealed,EXAMS
from panel52 import read

REPO = HERE.parents[1]

def validate():
    tag = sealed()
    def table(name):
        with (OUT/f'{name}.csv').open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        assert rows and all(None not in r for r in rows)
        return rows
    allrows = table('Mediciones')
    assert len(allrows)==len({r['video'] for r in allrows})==2688
    assert sum(r['52_estado'] in ('error ≥0,50 s','sin cruce','prematuro') for r in allrows)==len(table('Errores'))
    assert len(table('Subgrupos'))>100 and len(table('Relojes'))>=42
    for name in EXAMS:
        rows = [r for r in allrows if r['banco']==name]
        report = json.loads((HERE/'datos'/(name+'.json')).read_text())
        assert report['seal']==tag and report['meets']
        assert all(r['51_falso']=='True' or r['52_falso']=='False' for r in rows)
        assert sum(r['corte_verificado']=='True' for r in rows)==report['confirmed']
        assert sum(r['espera_verificada']=='True' for r in rows)==report['delayed']
        for arm,q in report['summary'].items():
            errors = [float(r[arm+'_error']) for r in rows if r[arm+'_error']]
            assert len(errors)==q['ok'] and sum(x<.5 for x in errors)==q['hits']
            assert abs(sum(errors)/len(errors)-q['mae'])<1.e-7
            assert sum(r[arm+'_falso']=='True' for r in rows)==q['fp']
            assert sum(r[arm+'_estado']=='prematuro' for r in rows)==q['early']
    for name,n in [('Explorar',9),('Pares',4)]:
        assert (OUT/(name+'.html')).read_text().count('data:video/mp4;base64,')==n
    print('Decisiones y tablas comprobadas',tag)

def pack():
    validate()
    for k in ['Plan.md','Decision.md','README.md','Metodo.md','Medir-52.command']:
        shutil.copy2(HERE/k,OUT/k)
    shutil.copytree(HERE/'datos',OUT/'datos',dirs_exist_ok=True)
    r, = [r for r in read('examen') if r['key'].startswith('2e6514cf')]
    sample = BANK['examen'][0]/'clips'/(r['key']+'.mp4')
    assert sha256(sample.read_bytes()).hexdigest()==r['sha256']
    shutil.copy2(sample,OUT/'Ejemplo-simulado.mp4')
    files = {}
    for line in (HERE/'dependencias.txt').read_text().splitlines():
        path = REPO/line
        assert path.resolve().is_relative_to(REPO) and path.is_file()
        files['Capilar/'+line] = path
    for name in ['pesos.sha256','red.sha256']:
        for line in (HERE/name).read_text().splitlines():
            _,file = line.split()
            files['Capilar/build/r52/'+file] = ROOT/file
    for p in HERE.rglob('*'):
        if p.is_file() and p.suffix in ('.sh','.command','.py','.sha256','.cjs','.html','.md','.json','.txt'):
            files['Capilar/'+p.relative_to(REPO).as_posix()] = p
    for p in OUT.rglob('*'):
        if p.is_file() and (p.suffix in ('.command','.html','.md','.png','.json','.csv') or p.name=='Ejemplo-simulado.mp4'):
            files['outputs/Capilar-52/'+p.relative_to(OUT).as_posix()] = p
    archive = OUT/'Capilar-52.zip'
    with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=3) as z:
        for name,p in sorted(files.items()):
            z.write(p,name)
        z.writestr('LEEME.txt','Abrir outputs/Capilar-52/Explorar.html y Pares.html sin conexión.\n'
            'El informe y el método están en la misma carpeta. Para el lector se necesitan Python, bibliotecas y FFmpeg.\n'
            'La carpeta Capilar contiene código y pesos para inferencia local de investigación.\n'
            'No incluye entorno Python, bancos completos, videos personales ni una app instalable. Sin validación clínica.\n')
        z.writestr('archivos.sha256',''.join(sha256(p.read_bytes()).hexdigest()+'  '+name+'\n' for name,p in sorted(files.items())))
    with ZipFile(archive,'r') as z:
        assert z.testzip() is None
    (OUT/'Capilar-52.sha256').write_text(sha256(archive.read_bytes()).hexdigest()+'  '+archive.name+'\n')
    print(len(files),'archivos',archive.stat().st_size)

if __name__=='__main__':
    pack()
