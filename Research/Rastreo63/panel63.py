"""Informe portátil, sin comunicaciones externas. Las coordenadas reales solo se muestran para evaluar."""
import base64,csv,json,shutil
import cv2
import numpy as np
from inferir63 import HERE,ROOT,OUT,read,cached,digest
from ajustar63 import verify
from pixeles61 import CLOCK
from campo63 import read as observe,prev

def build(item,title):
    group=item['banco']
    rows,z=read(group)
    src=ROOT/group/'clips'/(item['clip']+'.mp4')
    assert digest(src)==item['sha256']
    idx=next(i for i,r in enumerate(rows) if r['key']==item['clip'])
    j=int(np.where(z['index']==idx)[0][0])
    raw=cached(group,'fin')
    obs,_=observe(src)
    assert np.array_equal(obs['z'],z['z'][j])
    geom=obs['geom']
    t,images,_=prev.decode(src)
    ids=np.abs(t[:,None]-geom['times'][None]).argmin(0)
    pics=images[ids]
    assert pics.shape==(64,160,90,3)
    sprite=pics.reshape(8,8,160,90,3).transpose(0,2,1,3,4).reshape(1280,720,3)
    ok,data=cv2.imencode('.webp',sprite,[cv2.IMWRITE_WEBP_QUALITY,90])
    assert ok
    field=geom['grid'][None]+geom['shift'][:,None,None,:]
    truth=z['flow'][j]
    def crop(a):return a[:,1:4,1:5].reshape(64,12,-1)
    def xy(f):return crop(field+f@geom['axes'])
    pred=xy(raw['flow'][j])
    target=xy(truth[...,:2])
    anchor=xy(0.*truth[...,:2])
    points=np.concatenate([pred,target,anchor,crop(truth[...,2]),crop(raw['spec'][j]),crop(raw['valid'][j])],axis=-1)
    aux=z['aux'][j,:,0]
    def value(k):return float(item[k]) if item[k] else None
    return dict(title=title,key=item['clip'],seed=item['mano'],at=value('objetivo'),prior=value('t62'),now=value('t63'),
       decision=item['decision'],delta=rows[idx]['start']-rows[idx]['onset'],
       image=base64.b64encode(data).decode(),points=np.round(points,3).tolist(),
       real=(1.-aux.astype(float)).round(4).tolist(),model=(1.-raw['d'][:,j].mean(0).astype(float)).round(4).tolist(),
       shine=truth[:,1:4,1:5,3].mean((1,2)).astype(float).round(4).tolist())

def main():
    verify()
    data=json.loads((HERE/'Resultados.json').read_text())
    with (OUT/'Decisiones.csv').open(encoding='utf-8-sig') as h:rows=list(csv.DictReader(h))
    bright=[a for a in rows if a['banco'] in ('brillo','giro') and a['ancla']=='ok']
    options=[
      ('Acierto con giro',lambda a:a['nueva']=='1' and a['acierto']=='1' and a['giro']=='1'),
      ('Brillo durante el cruce',lambda a:a['coincidencia']=='simultáneo' and a['decision']=='color oculto'),
      ('Error de más de medio segundo',lambda a:a['nueva']=='1' and a['acierto']=='0'),
      ('Recuperación lenta',lambda a:a['objetivo'] and float(a['objetivo'])>7. and a['decision']=='fuera del rango de rescate'),
      ('Falso positivo heredado',lambda a:a['falso']=='1' and a['nueva']=='0')]
    cases=[]
    for label,test in options:
        choices=[a for a in bright if test(a)]
        if not choices:continue
        item=choices[0]
        cases.append(build(item,label))
        if len(cases)==1:
            shutil.copy2(ROOT/item['banco']/'clips'/(item['clip']+'.mp4'),OUT/'ejemplo.mp4')
        print(label,item['clip'],flush=True)
    data.update(cases=cases,protection=json.loads((HERE/'Proteccion.json').read_text()),probe=json.loads((HERE/'Sonda.json').read_text()))
    template=(HERE/'Panel63.html').read_text()
    source=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    (OUT/'Informe.html').write_text(template.replace('__CAPILAR__',source))
    (ROOT/'ejemplos.json').write_text(json.dumps([v['key'] for v in cases]))

if __name__=='__main__':main()
