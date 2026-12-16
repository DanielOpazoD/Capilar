"""Gráfico de los resultados verificados de la prueba, sin cargar videos ni pesos."""
from pathlib import Path
from html import escape
import json
import sys


def plot(out):
    folder=Path(__file__).parent/'datos'
    trial=json.loads((folder/'examen.json').read_text())
    field=trial['overall']
    slow=trial['slow']
    pretty=lambda x:str(x).replace('.',',')
    def num(v):
        return pretty(f'{v:.2f}')
    def percent(v):
        return pretty(f'{100*v:.1f}')+' %'
    def seconds(v):
        return num(v)+' s'
    navy='#143249'
    mint='#08756b'
    dim='#476478'
    rust='#a64a2a'
    paper='#fff'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="1516" viewBox="0 0 1150 1516">',
           '<title>Capilar 35. Resultados en las nuevas familias sintéticas.</title>']
    def rect(x,y,w,h,c,r=0):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
    def txt(x,y,s,size=22,col=navy,weight=400,anchor='start'):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Helvetica Neue,Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{col}">{escape(str(s))}</text>')
    rect(0,0,1150,1516,'#edf3f2')
    rect(0,0,1150,159,navy)
    txt(50,44,'CAPILAR 35    /    EXAMEN NUEVO    /    VIDEOS SIMULADOS',18,'#88dfcd',700)
    txt(50,97,'¿Cuándo termina la recuperación del pulpejo?',45,paper,700)
    txt(50,134,'960 recuperaciones y 1.120 controles. Cada acierto exige un error inferior a 0,50 segundos.',22,'#d6e6ef')
    rect(35,182,1080,315,paper,18)
    txt(63,226,'Resultado global',30,navy,700)
    for x,s in [(460,'Medidos'),(635,'Aciertos'),(853,'Error medio'),(1082,'Falsas alarmas')]:
        txt(x,272,s,20,dim,600,'end')
    for i,(label,k) in enumerate([('34 combinado','base'),('34 con gemelos','stable'),('Capilar 35','final')]):
        y=312+52*i
        m=field[k]
        if i==2:
            rect(52,y-34,1046,48,'#e4f4ef',9)
        col=mint if i==2 else navy
        txt(65,y,label,24,col,650)
        for x,val in [(460,m['read']),(635,m['hits']),(853,seconds(m['mae'])),(1082,m['fp'])]:
            txt(x,y,val,25,col,700,'end')
    txt(63,472,f"Capilar 35 midió el {percent(field['final']['coverage'])} y acertó en el {percent(field['final']['accuracy'])} de sus lecturas.",22,dim)
    rect(35,518,1080,262,paper,18)
    n=slow['final']['n']
    txt(63,565,f'Rellenos de 6 segundos o más  ·  {n} maniobras',29,navy,700)
    for i,(k,s,c) in enumerate([('stable','34 con gemelos',dim),('final','Capilar 35',mint)]):
        y=600+64*i
        txt(64,y+25,s,22,c,600)
        rect(270,y,588,34,'#e4ebed',4)
        rect(270,y,588*slow[k]['hits']/n,34,c,4)
        txt(1084,y+26,str(slow[k]['hits'])+' aciertos',23,c,700,'end')
    txt(63,752,f"Error absoluto medio entre lecturas de {seconds(slow['stable']['mae'])} con 34 y {seconds(slow['final']['mae'])} con 35.",21,dim)
    rect(35,801,1080,251,paper,18)
    txt(63,849,'¿El reloj distingue dos finales cercanos?',29,navy,700)
    pair=trial['pairs']['adyacentes']['final']
    txt(63,886,f"En {pair['both']} pares con inicio idéntico y ambas cifras disponibles, la diferencia media fue de",21,dim)
    for j,(s,t,c) in enumerate([('Diferencia real',pair['final']['true'],navy),('34 con gemelos',pair['stable']['estimated'],dim),
                               ('Capilar 35',pair['final']['estimated'],mint)]):
        x=63+j*348
        txt(x,937,s,20,c,600)
        txt(x,991,seconds(t),40,c,700)
    txt(63,1027,'Una estimación cercana a la diferencia real indicaría buena sensibilidad al final.',20,dim)
    alt=json.loads((folder/'sombra.json').read_text())['all']['original']
    attrib=json.loads((folder/'atribucion.json').read_text())['totals']
    mobile=json.loads((folder/'destellos.json').read_text())['adicional']
    count=field['stable']['fp']+mobile['old']
    rect(35,1073,1080,314,paper,18)
    txt(63,1120,'¿Qué engañó al lector?',29,navy,700)
    txt(63,1156,f"Al añadir 560 controles con reflejos hubo {count} alarmas con 34 y {alt['fp']} con 35 entre 1.680 controles.",21,dim)
    for i,(key,label) in enumerate([('original','Escena original'),('sinFijo','Sin brillo fijo'),
                                    ('neutro','Foco de color neutro'),('sinMovil','Sin foco móvil')]):
        y=1181+i*39
        val=attrib[key]['fp']
        rect(340,y,565,24,'#e4ebed',4)
        rect(340,y,565*val/attrib[key]['tested'],24,rust,4)
        txt(64,y+19,label,21,navy)
        txt(1080,y+20,str(val)+' de '+str(attrib[key]['tested']),21,rust,700,'end')
    txt(63,1360,'Las barras muestran cuántos errores persistieron al repetir solo las escenas que fallaron.',20,dim)
    txt(50,1436,'Solo simulación. El rendimiento empeoró en algunos bancos anteriores.',22,navy,600)
    txt(50,1476,'La demostración permite cambiar el foco, el ruido o el final manteniendo la misma mano.',21,dim)
    out.write_text('\n'.join(parts+['</svg>'])+'\n')


if __name__=='__main__':
    plot(Path(sys.argv[1]))
