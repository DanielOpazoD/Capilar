"""Preparar la entrega local con los motores heredados del paquete de 57 ya verificado."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
from banco58 import HERE,OUT,ROOT
from banco57 import OUT as OLD
from examen58 import WEIGHTS
from examen58b import sealed as tag

def main():
    tag()
    OUT.mkdir(exist_ok=True)
    for name in ['Decision.md','Plan.md','Replica.md','Gradientes.md','Revision.md','README.md','Metodo.md','requisitos.txt','Medir-58.command']:
        shutil.copy2(HERE/name,OUT/name)
    shutil.copytree(HERE/'datos',OUT/'datos',dirs_exist_ok=True)
    previous = OLD/'Capilar-57.zip'
    assert (OLD/'Capilar-57.sha256').read_text().split()[0]==sha256(previous.read_bytes()).hexdigest()
    dest = OUT/'Capilar-58.zip'
    digest = []
    with ZipFile(previous) as old,ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=3) as z:
        def put(k,data):
            z.writestr(k,data)
            digest.append(sha256(data).hexdigest()+'  '+k+'\n')
        def local(k,f):
            z.write(f,k)
            digest.append(sha256(f.read_bytes()).hexdigest()+'  '+k+'\n')
        put('LEEME.txt',("""Abre outputs/Capilar-58/Explorar.html para explorar las decisiones sin conexión.
El visor permite explorar cinco grupos de tres finales con y sin reflejo.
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
            local('Capilar/build/r58/'+f,ROOT/f)
        for base in [HERE,OUT]:
            for f in sorted(base.rglob('*')):
                if f.is_file() and f.name not in ('Fable.md','Neon.md') and f.suffix in ('.py','.md','.sha256','.html','.sh','.command','.cjs','.mp4','.csv','.json','.png','.txt') and not f.name.startswith(('.','Capilar-58.')):
                    local(str(f.relative_to(HERE.parents[2])),f)
        assert len(z.namelist())==len(set(z.namelist()))
        z.writestr('archivos.sha256',''.join(digest))
    (OUT/'Capilar-58.sha256').write_text(sha256(dest.read_bytes()).hexdigest()+'  '+dest.name+'\n')
    print(len(digest),'archivos',dest.stat().st_size)

if __name__=='__main__':
    main()
