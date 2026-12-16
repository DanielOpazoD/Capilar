"""Exportación por escena después de puntuar. Solo casos sintéticos."""
import csv
from pathlib import Path
import sys
from puntuar24 import join


def export(w,out):
    with out.open('w',newline='',encoding='utf-8-sig') as stream:
        writer = csv.writer(stream,delimiter=';')
        writer.writerow(['banco','escena','condicion','camara','guante','vecino','control',
                         'T90_programado_s','T90_brillo_s','lector23_s','selector24_s',
                         'continua24_s','ortogonal24_s','motivo_selector','giro_real','giro_estimado','archivo'])
        def num(x):
            return '' if x is None else f'{x:.5f}'.replace('.',',')
        for split in ['prueba','confirmacion']:
            for row in join(w/split,w/(split+'.jsonl'),864):
                p,c = row['p'],row['cfg']
                writer.writerow([split,row['group']+1,row['condition'],row['camera'],
                                 *[int(c[k]) for k in ('glove','neighbor','control')],
                                 '' if c['control'] else num(c['t90']),num(row['light']['duration']),
                                 *[num(p.get(k)) for k in ('previous','value','adapted','orthogonal')],
                                 p['reason'],num(c['yaw']),num(p.get('angles',[None])[0]),row['key']+'.mp4'])


if __name__=='__main__':
    export(Path(sys.argv[1]),Path(sys.argv[2]))
