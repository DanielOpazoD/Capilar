"""Entrega autocontenida del visor y datos, con los parámetros adicionales del laboratorio."""
from hashlib import sha256
import csv,json,re,shutil
from zipfile import ZipFile,ZIP_DEFLATED
from banco48 import HERE,OUT
from examenC48 import sealed
from motor48 import MODEL

def package():
    sealed()
    for name in ('README.md','Metodo.md','Plan.md','PlanB.md','PlanC.md','PrimeraPrueba.md'):
        shutil.copyfile(HERE/name,OUT/name)
    (OUT/'datos').mkdir(exist_ok=True)
    for f in (HERE/'datos').glob('*.json'):
        json.loads(f.read_text())
        shutil.copyfile(f,OUT/'datos'/f.name)
    for f in ['Mediciones48.csv','Replica48B.csv','Final48C.csv']:
        with (OUT/f).open(encoding='utf-8-sig') as stream:
            rows = list(csv.reader(stream))
            assert len(rows)==(3721 if f.startswith('Mediciones') else 2161)
            assert all(len(row)==len(rows[0]) for row in rows)
    paths = []
    html = (OUT/'Explorar.html').read_text()
    clips = set(re.findall(r'clips/[0-9a-f]+\.mp4',html))
    assert len(clips)==20
    paths.extend(OUT/name for name in clips)
    for name in ('README.md','Metodo.md','Plan.md','PlanB.md','PlanC.md','PrimeraPrueba.md','Explorar.html',
                 'Mediciones48.csv','Replica48B.csv','Final48C.csv','Vista.png','Fable.md','Neon.md'):
        p = OUT/name
        if name not in ('Fable.md','Neon.md') or p.exists():
            paths.append(p)
    paths.extend((OUT/'datos').glob('*.json'))
    for p in paths:
        assert p.is_file() and p.stat().st_size
    dest = OUT/'Capilar-48.zip'
    with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
        for p in sorted(paths):
            z.write(p,p.relative_to(OUT))
        for p in sorted(HERE.iterdir()):
            if p.suffix in ('.py','.html','.sh','.cjs','.sha256'):
                z.write(p,'Research/Huella48/'+p.name)
        z.write(MODEL,'build/r48/'+MODEL.name)
    with ZipFile(dest) as z:
        assert z.testzip() is None
        assert all(k in z.namelist() for k in clips)
        assert len(set(z.namelist()))==len(z.namelist())
        print('archivos',len(z.namelist()),'bytes',dest.stat().st_size)
    print(sha256(dest.read_bytes()).hexdigest())

if __name__=='__main__':
    package()
