"""Gráfico reproducible con los resultados congelados del piloto."""
from pathlib import Path
import sys
import json
from html import escape

base=Path(__file__).resolve().parent/'datos'
d=json.loads((base/'Examen.json').read_text())
history=json.loads((base/'Historico.json').read_text())
W,H=1200,1010
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
       '<title>Resultados de Capilar 33 en simulaciones</title>']
ink='#132f40'
mute='#485e69'
green='#03786d'
gray='#b5c3cc'
orange='#ac491b'


def rect(x,y,w,h,color,r=0):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')


def text(x,y,s,size=21,c=ink,bold=False,anchor='start'):
    weight=700 if bold else 400
    parts.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{c}">{escape(s)}</text>')


def dec(x,k=1):
    return f'{x:.{k}f}'.replace('.',',')


def num(x):
    return f'{x:,}'.replace(',','.')


rect(0,0,W,H,'#fafaf7')
rect(0,0,12,H,green)
text(60,60,'CAPILAR    /    INVESTIGACIÓN LOCAL    /    33',18,green,True)
text(1140,60,'16 DIC 2026',18,mute,True,'end')
a,c=d['overall']['previo'],d['overall']['total']
text(60,121,f"{c['hits']-a['hits']} aciertos más en el examen nuevo",46,ink,True)
text(60,162,'1.152 recuperaciones simuladas. Un acierto exige un error absoluto inferior a 0,50 s.',24,mute)
for i,(key,label) in enumerate([('previo','32B'),('total','33')]):
    y=207+i*74
    m=d['overall'][key]
    text(60,y+28,label,26,ink,True)
    rect(164,y,735,38,'#e6ebeb',5)
    rect(164,y,735*m['coverage'],38,'#9badb9',5)
    rect(164,y,735*m['yieldAll'],38,green,5)
    text(178,y+27,num(m['hits'])+' aciertos',21,'#ffffff',True)
    text(1140,y+28,num(m['read'])+' lecturas',24,ink,True,'end')
for x,col,s in [(164,green,'Acierto'),(335,'#9badb9','Error de 0,50 s o más'),(660,'#e6ebeb','Sin cifra')]:
    rect(x,355,18,18,col,2)
    text(x+28,371,s,19,mute)
rect(60,407,1080,112,'#e2f1eb',12)
for x,t,s in [(88,f"{dec(100*a['coverage'])} → {dec(100*c['coverage'])} %",'Cobertura'),
              (457,f"{dec(a['mae'],2)} → {dec(c['mae'],2)} s",'Error medio absoluto'),
              (825,f"{a['fp']} → {c['fp']}",f"Falsas alarmas en {num(c['controls'])}")]:

    text(x,454,t,31,green,True)
    text(x,491,s,20,ink)
text(60,576,'Aciertos según el T90 simulado',30,ink,True)
for x,t in [(460,'Videos'),(680,'32B'),(880,'33'),(1135,'Diferencia')]:
    text(x,622,t,19,mute,True,'end')
for i,(key,name) in enumerate([('menor3','Menos de 3 s'),('3a6','De 3 a menos de 6 s'),('6a8','De 6 a menos de 8 s'),('8omas','8 s o más')]):
    v=d['details'][key]
    y=662+49*i
    delta=v['total']['hits']-v['previo']['hits']
    rect(60,y-29,1080,1,'#d2dedf')
    text(60,y,name,22)
    for x,val in [(460,v['previo']['n']),(680,v['previo']['hits']),(880,v['total']['hits'])]:
        text(x,y,num(val),22,ink,x==880,'end')
    text(1135,y,f'{delta:+d}',24,green if delta>0 else orange,True,'end')
rect(60,849,1080,3,ink)
a=history['overall']
text(60,892,'La mejora depende del tipo de video',25,ink,True)
text(60,931,f"En la ronda 31 se pasó de {a['previo']['hits']} a {a['total']['hits']} aciertos. Se mantuvieron 7 falsas alarmas en 1.176 controles.",21,mute)
text(60,973,'Simulaciones de laboratorio. El piloto permanece separado de las aplicaciones de macOS e iPhone.',19,mute)
parts.append('</svg>')
Path(sys.argv[1]).write_text('\n'.join(parts))
