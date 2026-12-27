"""Preparar el informe navegable y un paquete portátil sin vídeos privados ni ejecutables."""
from pathlib import Path
import shutil
from zipfile import ZipFile,ZIP_DEFLATED
from resumen45 import OUT,HERE


def run():
    src = (HERE/'README.md').read_text().replace('(datos/Resultados45.json)','(Resultados45.json)')
    notes = ('Metodo45.md','Protocolo.md','PlanB.md','PlanD.md','Final.md','Replica.md')
    for file in notes:
        shutil.copyfile(HERE/file,OUT/file)
    if all((OUT/name).exists() for name in ('Neon-45.md','Fable-45.md')):
        src += '\n[Revisión de Fable 5.2](Fable-45.md) · [Revisión de Gemini Neon](Neon-45.md)\n'
    (OUT/'Informe45.md').write_text(src)
    archive = OUT.parent/'Capilar-45-Resultados.zip'
    files = [OUT/k for k in (*notes,'Capilar45.html','Informe45.md','Mediciones45.csv','Resultados45.json')]
    files += [OUT/k for k in ('Fable-45.md','Neon-45.md') if (OUT/k).exists()]
    files += sorted((OUT/'ejemplos').glob('*.mp4'))
    with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=3) as f:
        for file in files:
            f.write(file,file.relative_to(OUT.parent))
    with ZipFile(archive) as f:
        assert f.testzip() is None
        print(archive.name,len(f.namelist()),archive.stat().st_size)


if __name__=='__main__':
    run()
