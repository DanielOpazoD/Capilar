"""Panel autónomo con las 17 lecturas añadidas. Solo imágenes de los clips simulados."""
from balance61 import *
import base64
import cv2 as cv
import shutil

def examples(added):
    by_key={r['video']:r for r in added}
    cases=[]
    for name in BANKS:
        rows,z=read_bank(name)
        for j,i in enumerate(z['index']):
            k=rows[i]['key']
            if k not in by_key:continue
            x=z['x'][j]
            def color(a):
                v=a.mean((1,2))
                return np.log((v[:,1]+8.)/(v[:,2]+8.))*100
            curve=color(x[:,3:11,3:9])-color(x[:,17:23,2:10])
            ok,b=cv.imencode('.png',np.hstack(x[:,:16]))
            assert ok
            r=by_key[k]
            cases.append(dict(bank=name,y=r['T90_simulado'],p=r['T90_61'],glove=r['guante'],spec=r['reflejo'],
                      fps=r['fps'],crf=r['crf'],error=r['error_abs61'],curve=np.round(curve,4).tolist(),
                      chips=base64.b64encode(b).decode(),id=k))
    assert len(cases)==len(added)
    return sorted(cases,key=lambda a:(a['bank']!='estres',-a['error']))

if __name__=='__main__':
    data,added=aggregate()
    data['cases']=examples(added)
    html=(HERE/'Panel61.html').read_text().replace('/*BALANCE61*/null',json.dumps(data,ensure_ascii=False,allow_nan=False))
    (OUT/'Informe.html').write_text(html)
    for k in ('examen','estres','replica'):
        for typ in ('acierto','error'):
            choices=[a for a in data['cases'] if a['bank']==k and (a['error']<.5)==(typ=='acierto')]
            if choices:
                sample=min(choices,key=lambda v:v['error']) if typ=='acierto' else choices[0]
                shutil.copy2(ROOT/k/'clips'/(sample['id']+'.mp4'),OUT/f'{k}-{typ}.mp4')
