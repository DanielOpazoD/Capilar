"""Combinar pronósticos ópticos verificables y avance simulado, sin cambiar la medición."""
import argparse,json
from pathlib import Path
import torch
from analizar47 import compare,decode,read,initial_frame,packet,predict,rows
from avance47 import predict_advance

def chronology(s,p):
    trace = rows(s,p)
    forecast = predict_advance(s,p)
    for v,f in zip(trace,forecast,strict=True):
        assert v['at']==f['at']
        v['simulador'] = f['future']
    return trace

def report(video,dest):
    if dest.suffix.lower()!='.json' or dest.resolve()==video.resolve():
        raise ValueError('El destino debe ser un JSON nuevo')
    answer = compare(video)
    trace = []
    t,im,raw = decode(video)
    if len(t) and t[-1]>=7.:
        z = read(t,im,raw,initial_frame(video))
        s = packet(z,t[-1])
        trace = chronology(s,predict(s))
    with dest.open('x') as f:
        json.dump(dict(**answer,visitas=trace,
             guia={'future':'Cambio de contraste óptico. Canales de contacto, punta y dos referencias de falange.',
                   'verified':'Diferencia realmente observada, pronóstico previo y error a plazo vencido.',
                   'simulador':'Predicciones experimentales entrenadas en simulaciones. Orden de cada par [señal, reloj].',
                   'points':'Avance en puntos porcentuales de la curva simulada en el plazo.',
                   'crossing':'Puntuación de probabilidad de cruzar en el plazo, sin validación clínica.'}),
                    f,allow_nan=False,ensure_ascii=False)
    return answer

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video',type=Path)
    parser.add_argument('destino',type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(report(args.video,args.destino),allow_nan=False,ensure_ascii=False,indent=2))
