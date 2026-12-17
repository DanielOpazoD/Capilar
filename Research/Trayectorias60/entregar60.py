"""Preparar la entrega local con los motores heredados del paquete de 59 ya verificado."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import shutil,subprocess
from banco60 import HERE,OUT,ROOT
from banco59 import OUT as OLD
from examen60 import WEIGHTS
from elegido60 import tag

def main():
    tag()
    OUT.mkdir(exist_ok=True)
    docs = ['Decision.md','Plan.md','Estres.md','README.md','Metodo.md','requisitos.txt',
            'Medir-60.command','Perfil-60.command','Revisar-60.command']
    for name in docs:
        shutil.copy2(HERE/name,OUT/name)
    shutil.copytree(HERE/'datos',OUT/'datos',dirs_exist_ok=True)
    previous = OLD/'Capilar-59.zip'
    assert (OLD/'Capilar-59.sha256').read_text().split()[0]==sha256(previous.read_bytes()).hexdigest()
    dest = OUT/'Capilar-60.zip'
    digest = []
    with ZipFile(previous) as old,ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=3) as z:
        def put(k,data):
            z.writestr(k,data)
            digest.append(sha256(data).hexdigest()+'  '+k+'\n')
        def local(k,f):
            z.write(f,k)
            digest.append(sha256(f.read_bytes()).hexdigest()+'  '+k+'\n')
        put('LEEME.txt',("""Abre outputs/Capilar-60/Resultados.html para examinar el rendimiento.
Abre outputs/Capilar-60/Explorar.html para revisar las decisiones sin conexión.
El visor muestra 25 zonas y permite recorrer las trayectorias y examinar los relojes.
Medir-60 entrega la lectura y Perfil-60 exporta un CSV.
Revisar-60 guarda un visor local con 50 cuadros reducidos del video autorizado.
El informe, los resultados y el método están en la misma carpeta.
El lector local utiliza Python, sus bibliotecas y FFmpeg. Ver Metodo.md.
La carpeta Capilar contiene código y modelos para inferencia local de investigación.
No incluye entorno Python, bancos completos, videos personales ni una app instalable.
Estas pruebas son simulaciones. Sin validación clínica.
""").encode())
        for item in old.infolist():
            if item.filename.startswith('Capilar/'):
                put(item.filename,old.read(item.filename))
        for name in WEIGHTS:
            h,f = (HERE/(name+'.sha256')).read_text().split()
            assert sha256((ROOT/f).read_bytes()).hexdigest()==h
            local('Capilar/build/r60/'+f,ROOT/f)
        # El directorio de salida puede contener revisiones privadas. Empaquetar
        # solo el código registrado, resultados agregados y ejemplos del panel.
        entries = subprocess.check_output(['git','ls-files','-z','--','.'],cwd=HERE)
        source = [HERE/k for k in entries.decode().split(chr(0)) if k]
        assert HERE/'leer60.py' in source and HERE/'README.md' in source
        allowed = docs+['Resultados.html','Explorar.html','Elegido.csv','Replica.csv','Relojes.csv',
            'Vista.png','Vista-movil.png','Aumento.png','Tabla.png','Revision-simulada.png',
            'Ejemplo-1.mp4','Ejemplo-2.mp4','Ejemplo-3.mp4']
        for f in source+[OUT/name for name in allowed]+[OUT/'datos'/p.name for p in source if p.parent==HERE/'datos']:
            assert f.is_file() and not f.is_symlink()
            local(str(f.relative_to(HERE.parents[2])),f)
        assert len(z.namelist())==len(set(z.namelist()))
        z.writestr('archivos.sha256',''.join(digest))
    (OUT/'Capilar-60.sha256').write_text(sha256(dest.read_bytes()).hexdigest()+'  '+dest.name+'\n')
    print(len(digest),'archivos',dest.stat().st_size)

if __name__=='__main__':
    main()
