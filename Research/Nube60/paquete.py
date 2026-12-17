"""Laboratorio portátil de NumPy. La copia offline no incluye el lanzador remoto."""
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_STORED
from hashlib import sha256
from comparar import validate,HERE,FOLDER
from banco60 import OUT

def export():
    m=validate()
    path=OUT/'Nube60'
    path.mkdir(exist_ok=True)
    files=['README.md','Plan.md','Revision.md','Cruzado.json','Mac.json','Probar-capas.command','comparar.py','Dockerfile','capas.py']
    names=list(m['files'])+['capas.py','Dockerfile','manifest.json']
    (path/'entrada').mkdir(exist_ok=True)
    plan=[(HERE/f,path/f) for f in files]+[(FOLDER/k,path/'entrada'/k) for k in names]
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
