"""Distribución cerrada de investigación con las versiones heredadas y los pesos del experimento."""
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import shutil,subprocess
from balance61 import OUT,HERE,ROOT,digest,seal,weights

def main():
    previous=OUT.parent/'Capilar-60'/'Capilar-60.zip'
    assert previous.with_suffix('.sha256').read_text().split()[0]==digest(previous)
    assert seal()==(HERE/'candado.sha256').read_text().strip()
    assert (HERE/'Balance.json').exists()
    dest=OUT/'Capilar-61.zip'
    for f in ['Laboratorio-61.command','README.md','Plan.md','Balance.json','Gpu.json','Politica.json']:
        shutil.copy2(HERE/f,OUT/f)
    shutil.copy2(HERE.parent/'Trayectorias60/requisitos.txt',OUT/'requisitos.txt')
    names=['Informe.html','Laboratorio-61.command','README.md','Plan.md','Balance.json','Gpu.json',
           'Politica.json','Decisiones.csv','requisitos.txt','estres-error.mp4','examen-acierto.mp4',
           'examen-error.mp4','replica-acierto.mp4','replica-error.mp4']
    allow=subprocess.check_output(['git','ls-files','-z','--','.'],cwd=HERE).decode().split(chr(0))
    files=[HERE/n for n in allow if n]+[HERE.parent/'Nube60/cruce.py']+[OUT/f for f in names]
    for stage,arms in [('pre',1),('par',1),('fin',4),('duo',2)]:
        for n in range(3):
            files.append(ROOT/'gpu'/(stage+str(n)+'.json'))
            files.extend(ROOT/'gpu'/f'{stage}{n}-{j}.npz' for j in range(arms))
    files.append(ROOT/'gpu'/'timing.json')
    assert all(x in files for x in weights())
    with ZipFile(previous) as prior,ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=2) as archive:
        archive.writestr('LEEME.txt','''Capilar 61 · Laboratorio de investigación
Abre outputs/Capilar-61/Informe.html para ver las pruebas sin instalar nada.
En esa carpeta encontrarás las 3.408 decisiones, cinco videos simulados y el lector para macOS.
Para el lector conserva la carpeta Capilar. Lee outputs/Capilar-61/README.md.
El paquete no contiene videos de personas. No usar para decisiones clínicas.
'''.encode())
        for entry in prior.infolist():
            if entry.filename.startswith('Capilar/'):
                assert '..' not in entry.filename.split('/')
                archive.writestr(entry,prior.read(entry))
        for f in files:
            assert f.is_file() and not f.is_symlink()
            k=f.relative_to(HERE.parents[2])
            archive.write(f,str(k),compress_type=ZIP_STORED if f.suffix in ('.npz','.mp4') else ZIP_DEFLATED)
        assert len(archive.namelist())==len(set(archive.namelist()))
        print(len(archive.namelist()),flush=True)
    assert ZipFile(dest).testzip() is None
    dest.with_suffix('.sha256').write_text(digest(dest)+'  '+dest.name+'\n')
    print(dest.stat().st_size,flush=True)
if __name__=='__main__':main()
