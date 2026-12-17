"""Verificar coherencia de tablas y crear la entrega de investigación local."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import csv,json,shutil
from banco51 import OUT,HERE,ROOT
from examen51 import sealed

def main():
    sealed()
    for name in ['README.md','Metodo.md','Plan.md','Decision.md','Medir-51.command']:
        shutil.copy2(HERE/name,OUT/name)
    shutil.copytree(HERE/'datos',OUT/'datos',dirs_exist_ok=True)
    def read(filename):
        return json.loads((OUT/'datos'/filename).read_text())
    report = read('examen.json')
    assert report['meets'] and report['differences']['newfp']==0
    assert read('prefijos.json')['agree']==240
    assert len(read('errores.json')['twins'])==2
    for name,n in [('Mediciones',2880),('Errores',173),('Subgrupos',112),('Combinaciones',66)]:
        with (OUT/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            a = list(csv.reader(f))
        assert len(a)==n+1 and len(set(map(len,a)))==1,name
    with (OUT/'Mediciones.csv').open(encoding='utf-8-sig',newline='') as f:
        cases = list(csv.DictReader(f))
    assert len({c['video'] for c in cases})==2880
    assert sum(c['corte_verificado']=='True' for c in cases)==report['checked']==415
    for arm,q in report['summary'].items():
        errors = [float(c[arm+'_error']) for c in cases if c[arm+'_error']]
        assert len(errors)==q['ok'] and sum(x<.5 for x in errors)==q['hits']
        assert abs(sum(errors)/len(errors)-q['mae'])<1.e-7
        assert sum(c[arm+'_falso']=='True' for c in cases)==q['fp']
    assert all(c['50_falso']==c['51_falso'] for c in cases)
    for name,n in [('Explorar.html',8),('Pares.html',4)]:
        text = (OUT/name).read_text()
        assert text.count('data:video/mp4;base64,')==n
    files = {}
    for name in ['pesos.sha256','red.sha256']:
        for line in (HERE/name).read_text().splitlines():
            _,file = line.split()
            files['build/r51/'+file] = ROOT/file
    for p in HERE.rglob('*'):
        if p.is_file() and p.suffix in ('.md','.json','.py','.cjs','.command','.html','.sh','.sha256'):
            files['Research/Centro51/'+p.relative_to(HERE).as_posix()] = p
    for p in OUT.rglob('*'):
        if p.is_file() and p.suffix in ('.html','.md','.csv','.png','.command','.json'):
            files['Lectura/'+p.relative_to(OUT).as_posix()] = p
    archive = OUT/'Capilar-51.zip'
    with ZipFile(archive,'w',compression=ZIP_DEFLATED) as z:
        for name,p in sorted(files.items()):
            z.write(p,name)
        z.writestr('LEEME.txt','Abrir Lectura/Explorar.html y Lectura/Pares.html. Ambos funcionan sin conexión. El lector local requiere el proyecto Capilar y modelos anteriores. Ver Lectura/Metodo.md. Solo investigación en simulaciones.\n')
        z.writestr('SHA256.txt',''.join(sha256(p.read_bytes()).hexdigest()+'  '+name+'\n' for name,p in sorted(files.items())))
    with ZipFile(archive) as z:
        assert z.testzip() is None
        for name,p in files.items():
            assert z.read(name)==p.read_bytes()
    print('Entrega verificada',len(files),'archivos de trabajo, bytes',archive.stat().st_size)

if __name__=='__main__':
    main()
