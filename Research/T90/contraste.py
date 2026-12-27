"""Contrafactuales con el mismo calendario de cuadros que los vídeos que recibieron tiempo."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean
import subprocess
from desglose import ROOT, BASE, OUT

def rows(file):
    with file.open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def evaluate(inputs, scalar=False):
    cmd=[OUT/'Traza']+(['--scalar'] if scalar else [])
    buffer='\n'.join(' '.join(f'{t},{y}' for t,y in pairs) for pairs in inputs)+'\n'
    result=subprocess.run(cmd,input=buffer,check=True,text=True,capture_output=True)
    lines=result.stdout.splitlines()
    assert len(lines)==len(inputs)
    return [[float(v) if v!='NA' else None for v in line.split()] for line in lines]

def simulate():
    meta,inputs=[],[]
    for group in ['banco5','sala5','campo5']:
        with (BASE/'reserva215'/(group+'.jsonl')).open() as f:
            data={r['id']:r for r in map(json.loads,f)}
        for r in rows(BASE/'reserva214'/(group+'.csv')):
            z=data[r['id']]
            if r['expected']!='1' or 'seconds' not in z: continue
            T,p,start,hz=map(float,(r['t90'],r['power'],r['release'],r['fps']))
            t=[item[0]-start for item in z['coords']]
            ref=(T**p+max(t[0],0)**p)**(1/p)
            inputs.append([(q,10**(-(max(q,0)/T)**p)) for q in t])
            meta.append((T-1/hz,ref,z['seconds']+1/hz))
    out=[]
    pairs=evaluate(inputs)
    for name,subset in [('todas',range(len(meta))),('rapidas',[i for i,m in enumerate(meta) if m[0]<0.8])]:
        ids=[i for i in subset if all(x is not None for x in pairs[i])]
        def bias(mode):
            return round(mean((meta[i][2] if mode==2 else pairs[i][mode])-meta[i][1] for i in ids),6)
        out.append(dict(grupo=name,lecturas=len(subset),comparables=len(ids),
                        sesgo_ideal_s=bias(0),sesgo_8bits_s=bias(1),sesgo_video_s=bias(2)))
    with (OUT/'contraste.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print(out)

def scalar(ref):
    marks=rows(ref/'analisis'/'resultados_llene_capilar.csv')
    inputs=[]
    clean=[]
    for m in marks:
        data=rows(ref/'senales_csv'/(m['video']+'_signal.csv'))
        # El informe externo redondea las dos marcas a centésimas.
        clear=float(m['una_despejada_s'])
        first=min(range(len(data)),key=lambda i:abs(float(data[i]['t_s'])-clear))
        t0=float(m['inicio_retiro_barra_s'])
        inputs.append([(float(r['t_s'])-t0,float(r['redness_a'])) for r in data[first:] if r['redness_a']])
        usable=float(m['segundos_observados_tras_soltar'])
        clean.append([pair for pair in inputs[-1] if pair[0]<=usable+0.01])
    # Solo en build local. No publicar ni las series ni las imágenes externas.
    dest=OUT/'escalares-locales.csv'
    with dest.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['serie','oculto_s','t90_toda_s','t90_tramo_util_s','observado_hasta_s','util_hasta_s'])
        for i,(full,part,a,b) in enumerate(zip(inputs,clean,evaluate(inputs,True),evaluate(clean,True)),1):
            w.writerow([i,round(full[0][0],4),round(a[0],4) if a[0] else '',
                        round(b[0],4) if b[0] else '',round(full[-1][0],4),round(part[-1][0],4)])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--local',type=Path)
    opts=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    subprocess.run(['swiftc','-O','Sources/Signal.swift','Research/T90/Traza.swift',
                    '-o',OUT/'Traza'],cwd=ROOT,check=True)
    simulate()
    if opts.local:
        scalar(opts.local)
