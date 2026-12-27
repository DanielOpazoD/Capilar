"""Gráfico autónomo a partir de los resultados públicos de la ronda."""
from html import escape
import json
from pathlib import Path
import sys

def figure(out):
    root=Path(__file__).parent/'datos'
    def load(k):
        return json.loads((root/(k+'.json')).read_text())
    d=load('principal')
    site=load('sitio')['total']
    p=d['overall']
    old=p['base']
    new=p['total']
    navy='#102d3e'
    muted='#465e70'
    teal='#007364'
    rust='#ad4d29'
    gray='#71879d'
    white='#ffffff'
    buf=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1160" viewBox="0 0 1200 1160">',
         '<title>Capilar 34. Aciertos, cobertura y sensibilidad a los finales lentos en simulación.</title>',
         '<rect width="1200" height="1160" fill="#f3f6f5"/>']
    def rect(x,y,w,h,c,r=0):
        buf.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
    def txt(x,y,s,size=21,color=navy,bold=400,anchor='start'):
        buf.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Helvetica Neue,Arial,sans-serif" font-size="{size}" font-weight="{bold}" fill="{color}">{escape(str(s))}</text>')
    def pct(v):
        return f'{v*100:.1f} %'.replace('.',',')
    def secs(v):
        return f'{v:.2f} s'.replace('.',',')
    rect(0,0,1200,166,navy)
    txt(52,46,'CAPILAR 34     /     EXAMEN PRINCIPAL     /     SIMULACIÓN',18,'#80d7c8',700)
    txt(52,103,'¿Cuántos tiempos quedaron a menos de 0,50 s?',46,white,700)
    txt(52,143,'1.152 recuperaciones y 1.440 controles en 360 escenas. Las repeticiones con ruido se evalúan aparte.',21,'#d8e7ef')
    rect(36,188,1128,325,white,18)
    for x,col,title in [(66,teal,'Acierto'),(248,'#a3b7ca','Error de 0,50 s o más'),(579,'#e4eaf0','Sin cifra')]:
        rect(x,218,21,21,col,3)
        txt(x+30,235,title,20)
    for i,(label,r) in enumerate([('Capilar 33',old),('Capilar 34',new)]):
        y=266+i*76
        txt(66,y+36,label,23,navy,700)
        start=228
        for val,col,ink in [(r['hits'],teal,white),(r['read']-r['hits'],'#a3b7ca',navy),
                            (r['n']-r['read'],'#e4eaf0',navy)]:
            w=900*val/r['n']
            rect(start,y,w,56,col)
            txt(start+w/2,y+37,val,25,ink,700,'middle')
            start+=w
    txt(67,445,f"Capilar 34 acertó en el {pct(new['accuracy'])} de sus {new['read']} lecturas y en el {pct(new['yieldAll'])} de las 1.152 recuperaciones.",22,navy,600)
    txt(67,483,'De los 83 aciertos netos adicionales, 67 proceden de videos que Capilar 33 ya medía.',21,muted)
    for i,(name,key,fmt) in enumerate([('Cobertura','coverage',pct),('Error medio absoluto','mae',secs),
                                       ('Falsos positivos','fp',lambda x:f'{x} / 1.440')]):
        x=36+i*382
        rect(x,532,364,135,white,15)
        txt(x+26,570,name,22,muted,600)
        txt(x+26,618,fmt(new[key]),37,teal,700)
        txt(x+26,648,'Capilar 33     '+fmt(old[key]),19,muted)
    rect(36,686,1128,349,white,18)
    txt(65,734,'El mayor error ocurre al localizar el final',32,navy,700)
    txt(65,773,f"El centro siguió el dedo correcto en {site['center']} de {site['n']} lecturas una vez descubierto el pulpejo.",22,muted)
    txt(65,810,'Error medio de la retirada     0,006 s',22,navy,600)
    txt(652,810,'Error medio del final     0,932 s',22,navy,600)
    rect(65,834,1062,2,'#dce5e7')
    txt(65,875,'Cuando el inicio es idéntico y solo cambia el final lento',23,navy,700)
    fine=d['fino']['total']
    for i,(label,k,color) in enumerate([('Diferencia simulada','true',gray),('Diferencia estimada','estimated',rust)]):
        x=327
        y=893+i*42
        t=fine['total'][k]
        txt(66,y+21,label,20)
        rect(x,y,650*t,25,color,4)
        txt(x+650*t+16,y+21,secs(t),21,color,700)
    txt(65,1004,f"Promedios de {fine['both']} pares con ambas lecturas. El modelo todavía subestima los cambios pequeños.",20,muted)
    txt(52,1085,'Al repetir la prueba histórica, Capilar 34 acertó 709 veces y Capilar 31 acertó 725.',23,navy,600)
    txt(52,1123,'Resultados experimentales en videos sintéticos. Las aplicaciones de iPhone y Mac siguen sin cambios.',20,muted)
    out.write_text('\n'.join(buf+['</svg>'])+'\n')

if __name__=='__main__':
    figure(Path(sys.argv[1]))
