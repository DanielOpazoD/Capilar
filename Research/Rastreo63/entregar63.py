"""Paquete numérico de laboratorio. Sin cuentas, datos de personas ni archivos temporales de nube."""
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
from pathlib import Path
import shutil,subprocess,json
from inferir63 import HERE,ROOT,OUT,save,digest,paths
from proteccion63 import check
from ajustar63 import STAGES

def main():
    check()
    previous=OUT.parent/'Capilar-62/Capilar-62.zip'
    assert previous.with_suffix('.sha256').read_text().split()[0]==digest(previous)
    dest=OUT/'Capilar-63.zip'
    tracked=[HERE/s for s in subprocess.check_output(['git','ls-files','-z','--','.'],cwd=HERE).decode().split(chr(0)) if s]
    copies=['README.md','Plan.md','Adenda.md','Laboratorio-63.command','Gpu.json','Politica.json',
            'Resultados.json','Sonda.json','Proteccion.json']
    for k in copies:shutil.copy2(HERE/k,OUT/k)
    shutil.copy2(HERE.parent/'Trayectorias60/requisitos.txt',OUT/'requisitos.txt')
    names=copies+['Informe.html','ejemplo.mp4','requisitos.txt','Decisiones.csv','Contrastes.csv',
                    'Coincidencia.csv','Replica.csv','ProteccionRetrospectiva.csv']
    dist=[OUT/k for k in names]
    for phase in STAGES:
        tracked+=paths(phase)+[ROOT/'gpu'/f'{phase}{j}.json' for j in range(3)]
    tracked.append(ROOT/'gpu/timing.json')
    source=HERE.parents[2]
    with ZipFile(previous) as prior,ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=2) as output:
        output.writestr('LEEME.txt',('Capilar 63 · Investigación con datos simulados\n'
            'Abre outputs/Capilar-63/Informe.html para ver el estudio sin conexión.\n'
            'Para usar el lector en macOS, extrae el ZIP completo y consulta outputs/Capilar-63/README.md.\n'
            'Las mediciones son experimentales. Sin validación clínica.\n').encode())
        for item in prior.infolist():
            if item.filename.startswith('Capilar/'):
                assert '..' not in item.filename.split('/')
                output.writestr(item,prior.read(item))
        for f in tracked+dist:
            assert f.is_file() and not f.is_symlink() and 'nube' not in f.parts
            output.write(f,str(f.relative_to(source)),compress_type=ZIP_STORED if f.suffix in ('.npz','.mp4') else ZIP_DEFLATED)
        assert len(output.namelist())==len(set(output.namelist()))
        print('Archivos',len(output.namelist()))
    with ZipFile(dest) as z:assert z.testzip() is None
    dest.with_suffix('.sha256').write_text(digest(dest)+'  '+dest.name+'\n')
    print('Bytes',dest.stat().st_size)

if __name__=='__main__':main()
