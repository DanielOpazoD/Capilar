"""Laboratorio portátil de NumPy. La copia offline no incluye el lanzador remoto."""
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_STORED
from hashlib import sha256
from comparar import validate,HERE,FOLDER,BASE
from banco60 import OUT

def export():
    m=validate()
    path=OUT/'Nube60'
    path.mkdir(exist_ok=True)
    files=['README.md','Plan.md','Revision.md','Cruzado.json','Mac.json','Probar-capas.command','comparar.py','Dockerfile','capas.py']
    files.extend(['rendimiento.py','acelerador.py','contraste_gpu.py','verificar_gpu.py',
                  'ProtocoloGPU.md','Comparacion.md','Comparacion.json','Comparacion.html','panel_gpu.py'])
    files.extend(['Probar-GPU.command','ReplicaGPU.md','traslado.py','lote_gpu.py','evaluar_replica.py','comprobar_replica.py'])
    names=list(m['files'])+['capas.py','Dockerfile','manifest.json']
    (path/'entrada').mkdir(exist_ok=True)
    plan=[(HERE/f,path/f) for f in files]+[(FOLDER/k,path/'entrada'/k) for k in names]
    for source, relative in [('cuda','cuda'),('metal','metal_original'),('independiente','independiente')]:
        (path/relative).mkdir(exist_ok=True)
        keep = ['lecturas.npz','registro.json'] if source=='independiente' else ['red.npz','entrenamiento.json']
        if source=='cuda':
            keep.append('independiente.json')
        plan.extend((BASE/source/f,path/relative/f) for f in keep)
    for folder,keep in [('transferencia',['ajuste.json','regla.npz','ajuste.npz']),
                        ('replica',['lecturas.npz','registro.json']),
                        ('lote-cuda',['lote.json','regla.npz','ajuste.json','replica.json']),
                        ('lote-metal',['lote.json'])]:
        target=folder if folder!='lote-metal' else 'lote-metal-original'
        (path/target).mkdir(exist_ok=True)
        plan.extend((BASE/folder/f,path/target/f) for f in keep)
    if any(src.is_symlink() or not src.is_file() for src,_ in plan):
        raise ValueError('Algún elemento del paquete no es un archivo local.')
    dest=OUT/'Capilar-60-capas.zip'
    with ZipFile(dest,'w',compression=ZIP_STORED) as z:
        for src,dst in plan:
            shutil.copy2(src,dst)
            z.write(dst,str(dst.relative_to(OUT)))
    with ZipFile(dest) as z:
        assert z.testzip() is None and len(z.namelist())==len(plan)
    dest.with_suffix('.sha256').write_text(sha256(dest.read_bytes()).hexdigest()+'  '+dest.name+'\n')
if __name__=='__main__':
    export()
