"""Montar un informe sin conexión a partir de los agregados y los cortes individuales."""
import argparse
import csv
from pathlib import Path
import json
import shutil

DIR = Path(__file__).resolve().parent
WORK = DIR.parents[1]/'build/r39'
SETTINGS = [('resultado',''),('replica','B'),('ultima','C')]


def individual(file,key):
    videos = {}
    with file.open(encoding='utf-8-sig') as source:
        for r in csv.DictReader(source):
            if r['kind']!='positivo' or float(r['T'])<=10.:
                continue
            video = videos.setdefault(r['key'],dict(t=float(r['T']),id=r['group'],views={}))
            video['views'][r['label']] = [float(r['stop'])-float(r['start']) if r['stop'] else None,
                                         float(r['38c']) if r['38c'] else None,
                                         float(r[key]) if r[key] else None]
    return sorted(videos.values(),key=lambda v:v['id'])


def generate(folder,local=False,count=3):
    folder.mkdir(exist_ok=True,parents=True)
    blocks = []
    source = WORK if local else DIR/'datos'
    for result,extra in SETTINGS[:count]:
        def load(name):
            return json.loads((source/(name+'.json')).read_text())
        views = individual(WORK/(result+'.csv'),'39'+extra)
        out = load(result)
        assert len(views)==out['audit']['39'+extra]['long']
        blocks.append(dict(metrics=out,video=load('relecturas'+extra),files=views))
        shutil.copyfile(WORK/(result+'.csv'),folder/('Cortes39'+extra+'.csv'))
        if folder.resolve()==(DIR.parents[2]/'outputs/Capilar-39').resolve():
            shutil.copy2(DIR/('Capilar39'+extra+'.command'),folder/('Capilar39'+extra+'.command'))
    content = json.dumps(blocks,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')
    page = (DIR/'informe39.html').read_text().replace('__DATA39__',content)
    if (folder/'Ejemplos/02-completo.mp4').is_file():
        links = ' &nbsp; · &nbsp; '.join(f'<a href="Ejemplos/{i}-{kind}.mp4">Par {i} {kind}</a>'
                                     for i in ('01','02') for kind in ('corto','completo'))
        page = page.replace('<p id="demo39"></p>',
                            '<p>Videos sintéticos de 39C. El primer par muestra un acierto y el segundo una medición prematura.</p><p>'+links+'</p>')
    if not (folder/'Revision-Neon.md').is_file():
        page = page.replace(' &nbsp; · &nbsp; <a href="Revision-Neon.md">Revisión de Gemini Neon</a>','')
    (folder/'Capilar39.html').write_text(page)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',nargs='?',type=Path,default=DIR.parents[2]/'outputs/Capilar-39')
    cli.add_argument('--local',action='store_true')
    args = cli.parse_args()
    generate(args.folder,args.local)
