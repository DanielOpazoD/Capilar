"""Diagrama vectorial a partir de un MP4 y las predicciones del examen."""
import base64
from html import escape
import json
from pathlib import Path
import subprocess
import sys

import cv2 as cv
import numpy as np

from fisica import remaining
from seguir32 import sample,load,localize,predict,reduced

DEMO = '92ce92cae5e4f9c8392c'
PALETTE = ['#182E42','#39D5B2','#267884','#A4B0C7','#E09B68','#FFD59A','#7F83F1']
INK = '#132D41'
TEAL = '#007F72'
BLUE = '#4459BB'
GRAY = '#466079'
RED = '#B03F39'


def uri(img):
    return 'data:image/png;base64,'+base64.b64encode(cv.imencode('.png',img)[1]).decode()


def tracks(work,bank,key):
    d = work/bank
    def get(name):
        with (d/(name+'.jsonl')).open() as f:
            return next(r for r in map(json.loads,f) if r['key']==key)
    return d/'clips'/(key+'.mp4'),get('truth'),get('salida')


def render(work,out):
    path,r,p = tracks(work,'previa0',DEMO)
    frames = sample(path)
    t,im = frames[:2]
    net = load(work/'partes32.pt')
    z = localize(frames,net)
    tend = p['start']+p['estimate32']
    early = z['images'][0]
    last = np.argmin(abs(t-tend))
    pre = z['pre']
    x = np.concatenate([reduced(im[k,:,:,::-1]) for k in (pre,early)],axis=2)
    _,_,labels = predict(net,x[None])
    colors = np.array([list(bytes.fromhex(c[1:]))[::-1] for c in PALETTE],dtype='uint8')
    mask = cv.resize(colors[labels[0,1]],(90,128),interpolation=cv.INTER_NEAREST_EXACT)
    total = json.loads((out/'Testigo.json').read_text())['positivos']['testigo']
    s = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1480 1010" width="1480" height="1010">']
    def rect(x,y,w,h,fill,r=0):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
    def text(x,y,txt,size=22,color=INK,bold=False,pos='start'):
        weight = 700 if bold else 400
        s.append(f'<text x="{x}" y="{y}" text-anchor="{pos}" fill="{color}" font-family="Arial" font-weight="{weight}" font-size="{size}">{escape(txt)}</text>')
    def line(x,y,a,b,col,width=2,dash=''):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        s.append(f'<path d="M{x} {y} L{a} {b}" stroke="{col}" stroke-width="{width}" fill="none"{d}/>')
    def circle(x,y,r,c,fill='none',w=3):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="{w}"/>')
    def mark(left,point,col):
        x,y = left+2*(point[0]+.5),236+2*(point[1]+.5-15)
        circle(x,y,14,'#152D3F',w=7)
        circle(x,y,14,col,w=3.2)
        circle(x,y,3,col,col,1)
    def pic(left,a):
        s.append(f'<image x="{left}" y="236" width="180" height="210" xlink:href="{uri(a[15:120])}"/>')
    def decimal(a):
        return f'{a:.2f}'.replace('.',',')
    rect(0,0,1480,1010,'#F0F5F7')
    rect(0,0,1480,144,INK)
    text(50,43,'CAPILAR  32     /     LABORATORIO DE VISIÓN  ·  PRUEBA B',18,'#69DFCB',True)
    text(50,103,'¿El reloj sigue al mismo pulpejo?',48,'white',True)
    text(1426,54,'EJEMPLO SIMULADO',17,'#B5CCDF',True,'end')
    text(1426,98,'Dos dedos  ·  Operador con guante',23,'white',False,'end')
    titles = ['Contacto','Anatomía','Zona visible','Final estimado']
    captions = [('Una red estima el sitio','antes de la retirada.'),('La red distingue el pulpejo','de la falange y del vecino.'),
                ('El reloj ya empezó con','la retirada del operador.'),('Se comprueba el sitio','al estimar el T90.')]
    for i,(title,desc) in enumerate(zip(titles,captions,strict=True)):
        a = 40+i*354
        rect(a,169,338,372,'white',18)
        text(a+23,211,'0'+str(i+1),21,TEAL,True)
        text(a+66,211,title,25,INK,True)
        left = a+79
        pic(left,[im[pre],mask,im[early],im[last]][i])
        if i>=2:
            j = early if i==2 else last
            q = p['new']
            center = q['center'][np.argmin(abs(np.array(q['time'])-t[j]))]
            mark(left,center,'#46F4CC')
        for v,txt in enumerate(desc):
            text(a+169,485+v*27,txt,20,GRAY,False,'middle')
    rect(40,562,895,386,'white',18)
    text(69,606,'¿Cómo se mide el tiempo?',28,INK,True)
    text(69,642,'La curva representa la recuperación que programamos en este ejemplo.',19,GRAY)
    x0,x1,y0,y1 = 142,887,871,683
    def sx(v):
        return x0+(x1-x0)*v/7
    def sy(v):
        return y0-(y0-y1)*v
    for a in [0,.5,.9]:
        line(x0,sy(a),x1,sy(a),'#BDD0DC',1.8,'5 5' if a else '')
        text(x0-14,sy(a)+5,str(round(a*100))+' %',17,GRAY,False,'end')
    for a in [0,1,2,3,4,5,6,7]:
        text(sx(a),898,str(a)+' s',16,GRAY,False,'middle')
    curve = ' '.join(f'{sx(q):.1f},{sy(1-remaining(q,r["T"],r["shape"])):.1f}' for q in np.linspace(0,7,161))
    s.append(f'<polyline points="{curve}" fill="none" stroke="{TEAL}" stroke-width="5"/>')
    line(x0,y1,x0,y0,INK,2)
    text(x0+13,727,'Inicio de la retirada',17,INK,True)
    line(sx(r['T']),sy(.9),sx(r['T']),y0,TEAL,2,'5 4')
    circle(sx(r['T']),sy(.9),6,TEAL,'white')
    line(sx(p['estimate32']),y1,sx(p['estimate32']),y0,BLUE,3)
    tx = sx(p['estimate32'])+13
    text(tx,737,'T90 simulado',17,TEAL,True)
    text(tx,765,decimal(r['T'])+' s',22,TEAL,True)
    text(tx,820,'Predicción de la red',17,BLUE,True)
    text(tx,846,decimal(p['estimate32'])+' s',22,BLUE,True)
    text(69,929,'El 90 % se refiere al cambio recuperado desde el blanqueamiento.',18,GRAY)
    rect(955,562,485,386,'white',18)
    text(984,606,'¿Cuántas veces acierta?',27,INK,True)
    text(984,642,'800 recuperaciones en videos simulados',19,GRAY)
    for i,(name,n) in enumerate([('Cifras en el pulpejo correcto',total['pad']),('Cerca del centro de presión',total['near']),
                                  ('Error menor de 0,50 s',total['hits'])]):
        y = 692+83*i
        text(984,y,name,20,INK)
        text(1406,y,str(n),24,TEAL,True,'end')
        rect(984,y+15,423,14,'#E2EDF0',7)
        rect(984,y+15,423*n/800,14,TEAL,7)
    text(984,924,'Cada barra se calcula sobre los 800 videos.',17,GRAY)
    text(44,985,'El círculo indica el centro seguido. La cámara observa color y movimiento. No identifica los mismos capilares.',19,GRAY)
    text(1438,985,'Sin validación clínica',18,INK,True,'end')
    s.append('</svg>')
    svg = out/'Capilar32.svg'
    svg.write_text('\n'.join(s))
    subprocess.run(['rsvg-convert',str(svg),'-o',str(out/'Capilar32.png')],check=True)


if __name__=='__main__':
    render(*map(Path,sys.argv[1:]))
