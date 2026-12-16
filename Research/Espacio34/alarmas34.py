"""Intervenir un factor por vez en los dos controles que confundieron a ambos lectores."""
import csv
import torch
from analizar34 import read
from datos34 import ROOT,labels,save
from simular34 import Light


def run():
    with (ROOT/'replica.csv').open(encoding='utf-8-sig') as f:
        rows=[r for r in csv.DictReader(f) if not float(r['T']) and r['total']]
    out=[]
    folder=ROOT/'intervencion'
    folder.mkdir(exist_ok=True)
    truth=labels('adversos')
    for item in rows:
        assert item['base'] and item['bank']=='adversos'
        r=truth[item['key']]
        assert not r['T']
        scene=Light(r)
        for name,update in [('original',{}),('sin foco móvil',dict(sweep=0.)),
                            ('sin destello fijo',dict(spot=0.)),('sin ambos',dict(spot=0.,sweep=0.))]:
            if update:
                config=dict(r,**update,key=r['key']+'-'+str(len(out)))
                scene.render(config,folder)
                path=folder/(config['key']+'.mp4')
            else:
                path=ROOT/'adversos/clips'/(r['key']+'.mp4')
            ans,_=read(path,rescue=True,contrast=True)
            if not update:
                assert abs(ans['t90_s']-float(item['total']))<.0002
            out.append(dict(family=r['seed'],kind=r['kind'],change=name,T=ans.get('t90_s'),
                            reason=ans.get('motivo'),neighbor=r['neighbor'],start=ans.get('retirada_s')))
            print(r['kind'],name,ans.get('t90_s'),ans.get('motivo'),flush=True)
    save(ROOT/'alarmas.json',out)


if __name__=='__main__':
    torch.set_num_threads(2)
    run()
