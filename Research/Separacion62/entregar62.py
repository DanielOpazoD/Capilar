"""Distribución de investigación. Lista cerrada de salidas y pesos numéricos, sin configuración de cuentas."""
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import csv,json,shutil,subprocess
from inferir62 import HERE,ROOT,OUT,weights,digest
from reposo62 import check2

def main():
    check2()
    previous=OUT.parent/'Capilar-61'/'Capilar-61.zip'
    assert previous.with_suffix('.sha256').read_text().split()[0]==digest(previous)
    dest=OUT/'Capilar-62.zip'
    copy=['Laboratorio-62.command','README.md','Plan.md','Adenda.md','Balance.json','Gpu.json','Politica.json',
          'Pares.json','Confirmacion.json','Orientacion.json','Combinacion.md','Combinacion.json']
    for f in copy:shutil.copy2(HERE/f,OUT/f)
    shutil.copy2(HERE.parent/'Trayectorias60/requisitos.txt',OUT/'requisitos.txt')
    with (OUT/'Combinacion.csv').open(encoding='utf-8-sig') as f:
        first=next(row for row in csv.DictReader(f) if row['complemento']=='1')
    src=ROOT/first['banco']/'clips'/(first['clip']+'.mp4')
    assert digest(src)==first['sha256']
    shutil.copy2(src,OUT/'ejemplo-consenso.mp4')
    names=copy+['ejemplo-consenso.mp4','Informe.html','Decisiones.csv','Confirmacion.csv','Retrospectiva.csv','Controles.csv','Combinacion.csv',
         'requisitos.txt']+json.loads((ROOT/'samples.json').read_text())
    allow=subprocess.check_output(['git','ls-files','-z','--','.'],cwd=HERE).decode().split(chr(0))
    files=[HERE/f for f in allow if f]+[OUT/f for f in names]
    for stage,arms in [('pre',1),('fin',3),('rev',1)]:
        for n in range(3):
            files.append(ROOT/'gpu'/(stage+str(n)+'.json'))
            files.extend(ROOT/'gpu'/f'{stage}{n}-{j}.npz' for j in range(arms))
    files.extend([ROOT/'gpu'/'timing.json',ROOT/'orientacion.npz'])
    assert all(f in files for f in weights())
    base=HERE.parents[2]
    with ZipFile(previous) as prior,ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=2) as archive:
        archive.writestr('LEEME.txt','''Capilar 62 · Solo investigación
Abre outputs/Capilar-62/Informe.html para revisar los resultados sin conexión.
La primera prueba y la confirmación independiente se presentan por separado.
Consulta outputs/Capilar-62/README.md antes de usar Laboratorio-62.command.
Conserva la carpeta Capilar al extraer el paquete. No hay grabaciones personales.
Los tiempos son experimentales. No usar para decisiones clínicas.
'''.encode())
        for entry in prior.infolist():
            if entry.filename.startswith('Capilar/'):
                assert '..' not in entry.filename.split('/')
                archive.writestr(entry,prior.read(entry))
        for f in files:
            assert f.is_file() and not f.is_symlink() and 'nube' not in f.parts
            archive.write(f,str(f.relative_to(base)),compress_type=ZIP_STORED if f.suffix in ('.npz','.mp4') else ZIP_DEFLATED)
        assert len(archive.namelist())==len(set(archive.namelist()))
        print('Archivos',len(archive.namelist()),flush=True)
    with ZipFile(dest) as z:assert z.testzip() is None
    dest.with_suffix('.sha256').write_text(digest(dest)+'  '+dest.name+'\n')
    print(dest.stat().st_size,flush=True)
if __name__=='__main__':main()
