"""Crear un experimento local de una maniobra con los parámetros elegidos."""
import argparse
import os
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import Take, GLOVES, FAMILIES, SITES, generate


def bounded(lower,upper,kind=float):
    def parse(value):
        x=kind(value)
        if lower<=x<=upper:return x
        raise argparse.ArgumentTypeError(f'Se espera un valor entre {lower} y {upper}')
    return parse


def options(argv):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destino',type=Path,help='Carpeta nueva para los vídeos y las referencias')
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--t90',type=bounded(.5,10),help='T90 físico programado en segundos')
    mode.add_argument('--control',action='store_true',help='Sin respuesta del pulpejo')
    p.add_argument('--semilla',type=bounded(0,2**32-1,int),default=12345)
    p.add_argument('--escena',choices=SITES[0]+SITES[1],default='basal')
    p.add_argument('--operador',choices=('sin_guante',)+GLOVES,default='sin_guante')
    p.add_argument('--curva',choices=FAMILIES,default='simple')
    p.add_argument('--luz',choices=('fija','balance','exposicion'),default='fija')
    p.add_argument('--brillo',choices=('ninguno','fijo','movil'),default='ninguno')
    p.add_argument('--fps',type=int,choices=(20,25,30,36),default=30)
    p.add_argument('--crf',type=bounded(1,38,int),default=8)
    p.add_argument('--comparar-crf',type=bounded(1,38,int),help='Otra compresión del mismo RGB')
    p.add_argument('--movimiento',type=bounded(0,3),default=0,help='Desplazamiento en píxeles')
    p.add_argument('--ruido',type=bounded(0,5),default=0)
    p.add_argument('--ganancia',type=bounded(.05,2),default=1)
    p.add_argument('--retencion',type=bounded(0,1),default=0,help='Retención por imagen en segundos')
    p.add_argument('--bits',type=int,choices=(5,6,7,8),default=8)
    p.add_argument('--reposo',type=bounded(0,3),default=1.5)
    p.add_argument('--retirada',type=bounded(.015,.5),default=.12,help='Tiempo de desplazamiento de un radio')
    p.add_argument('--despues',type=bounded(.25,30),default=20,help='Grabación tras la retirada en segundos')
    x=p.parse_args(argv)
    if x.destino.exists():p.error('La carpeta de destino ya existe')
    if x.comparar_crf==x.crf:p.error('Elige dos niveles de compresión diferentes')
    if x.control and x.escena not in ('basal','vecino'):
        p.error('Los controles admiten las escenas basal y vecino')
    site=x.escena
    if x.control:
        site='sin_palidez' if site=='basal' else 'doble_flash'
    kind='control' if x.control else ('corte' if x.despues<=x.t90 else 'completo')
    a=Take(x.semilla,site,x.operador,'control' if x.control else x.curva,
           x.t90 or 0,x.despues,x.reposo,x.retirada,kind=kind,crf=x.crf,motion=x.movimiento,
           light=x.luz,spot=x.brillo,noise=x.ruido,gain=x.ganancia,rate=x.fps,
           repeat=x.retencion,bits=x.bits,no_response=x.control)
    return x.destino,[a]+([replace(a,crf=x.comparar_crf,variant='compresion')] if x.comparar_crf else [])


def main():
    dest,takes=options(sys.argv[1:])
    dest.mkdir(parents=True)
    os.chdir(dest)
    rows=generate('muestra',[('muestra',i,t) for i,t in enumerate(takes)])
    print(Path('build/muestra.csv').resolve())
    for row in rows:
        print(row['id']+'.mp4',row['registro'],row['calidad'],row['sha_rgb'])


if __name__=='__main__':
    main()
