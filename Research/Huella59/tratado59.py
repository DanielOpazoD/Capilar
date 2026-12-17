"""Generar el tratado y sus gráficos vectoriales a partir de los cuadros publicados."""
import json,re,html,math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor,Color,white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2]/'outputs/Capilar-59'
def data(n):
    return json.loads((HERE/f'datos/{n}.json').read_text())
refs = data('Referencias')
summary = data('Trayectoria')
demo = data('Ejemplo')
fonts = Path('/System/Library/Fonts/Supplemental')
for name,f in [('R','Arial'),('RB','Arial Bold'),('G','Georgia'),('GB','Georgia Bold'),('U','Arial Unicode')]:
    pm.registerFont(TTFont(name,str(fonts/(f+'.ttf'))))
pm.registerFontFamily('R',normal='R',bold='RB',italic='R',boldItalic='RB')
pm.registerFontFamily('G',normal='G',bold='GB',italic='G',boldItalic='GB')
W,H = A4
L = 49
D = W-2*L
ink = HexColor('#112F3C')
txt = HexColor('#223D4B')
muted = HexColor('#506C75')
accent = HexColor('#006D64')
pale = HexColor('#E6F3EF')
light = HexColor('#F2F6F6')
line = HexColor('#D1E2E2')
gold = HexColor('#AB4D14')
c = canvas.Canvas(str(OUT/'Tratado-Capilar-59.pdf'),pagesize=A4,pageCompression=1)
c.setTitle('Cuándo vuelve el color · Tratado de Capilar 59')
c.setAuthor('Capilar · Laboratorio de investigación')
c.setSubject('Medición óptica del pulpejo y límites de la inferencia por video')
def label(x,y,text,size=10,font='R',color=txt,align='left'):
    c.setFillColor(color)
    c.setFont(font,size)
    getattr(c,{'left':'drawString','right':'drawRightString','center':'drawCentredString'}[align])(x,y,text)
def stroke(x,y,x2,y2,col=line,w=.65):
    c.setStrokeColor(col)
    c.setLineWidth(w)
    c.line(x,y,x2,y2)
def box(x,y,w,h,col,r=0):
    c.setFillColor(col)
    c.roundRect(x,y,w,h,r,stroke=0,fill=1)
def color(v):
    palette = [(236,244,242),(137,207,182),(30,139,119),(7,62,75)]
    i = min(2,int(v*3))
    return Color(*(min(1.,max(0.,(a+(b-a)*(3*v-i))/255.)) for a,b in zip(palette[i],palette[i+1])))
def mesh(x,y,values,s):
    for j,a in enumerate(values):
        box(x+(j%5)*s,y-(1+j//5)*s,s-1.8,s-1.8,color(a),s*.13)
def clean(s):
    return html.escape(s,quote=False)
def rich(s):
    s = clean(s)
    s = re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    s = re.sub(r'\[([PG]\d+)\]',lambda z:'<link href="'+clean(refs[z[1]]['url'])+'" color="#006D64">['+z[1]+']</link>',s)
    return re.sub(r'[ᵢ₀∞₁₂₃Στ≈]',lambda z:'<font name="U">'+z[0]+'</font>',s)
def para(s,size=11,leading=None,font='R',color=txt,align=0,raw=False):
    return Paragraph(s if raw else rich(s),ParagraphStyle('base',fontName=font,fontSize=size,
       textColor=color,leading=leading or size*1.42,alignment=align,spaceBefore=0,spaceAfter=0,
       splitLongWords=False,allowWidows=0,allowOrphans=0))
def fit_line(x,y,text,maxw,size,font,col):
    f=min(size,size*maxw/max(1,pm.stringWidth(text,font,size)))
    label(x,y,text,f,font,col)
def base(n,title,section):
    c.bookmarkPage('sec'+str(n))
    c.addOutlineEntry(str(n).zfill(2)+'    '+title,'sec'+str(n))
    label(L,H-38,'CAPILAR   /   59',10,'RB',accent)
    label(W-L,H-38,section.upper(),8.7,'RB',muted,'right')
    stroke(L,H-50,W-L,H-50)
    label(L,H-83,str(n).zfill(2),15,'RB',accent)
    fit_line(L+35,H-84,title,D-35,22,'G',ink)
    stroke(L,46,W-L,46)
    label(L,28,'Laboratorio de medición óptica    /    Simulación sin validación clínica',8.4,'R',muted)
    label(W-L,28,str(n).zfill(2),9,'RB',ink,'right')

def cover():
    box(0,0,W,H,HexColor('#F5F9F8'))
    box(0,H-12,W,12,accent)
    label(L,H-65,'CAPILAR    /    59',13,'RB',accent)
    label(W-L,H-65,'17 DE DICIEMBRE DE 2026',9,'RB',muted,'right')
    stroke(L,H-82,W-L,H-82)
    label(L,H-164,'¿Cuándo vuelve',48,'G',ink)
    label(L,H-220,'el color?',48,'G',accent)
    label(L,H-266,'Tratado sobre la medición del relleno capilar en video',16,'R',txt)
    label(L,H-290,'Qué ve la cámara, qué infiere la red y qué queda por demostrar',12,'R',muted)
    for j,(k,name) in enumerate([('y','Huella simulada'),('origin','Reconstrucción inicial'),('residual','Estimación a los 2,46 s')]):
        x=L+j*177
        mesh(x,H-341,demo[k],28.4)
        label(x,H-507,name,10.5,'RB',ink)
    label(L,H-540,'Una misma mano simulada  /  25 zonas seguidas en el pulpejo  /  Capilar 59',9.6,'R',muted)
    stroke(L,255,W-L,255)
    for i,(v,u) in enumerate([('4.344','videos simulados'),('560','manos generadas'),('11','políticas comparadas')]):
        x=L+177*i
        label(x,210,v,26,'G',ink)
        label(x,191,u,10.2,'R',muted)
    p=para('Un estudio de ingeniería y de los límites de la medición. La evidencia experimental propia procede de simulaciones. No se ha demostrado superioridad frente al conteo humano en pacientes.',11.7,16.2)
    p.wrap(D,130);p.drawOn(c,L,86)
    label(L,39,'INVESTIGACIÓN    /    HISTORIA DEL PROYECTO, CÓDIGO Y EVIDENCIA EXTERNA',8.3,'RB',accent)
    c.showPage()

def chart(y):
    left=L+117
    right=W-L-48
    def x(k):
        return left+(k+20)*(right-left)/80
    keys=list(summary['resumen'])[1:]
    for k in [-20,0,20,40,60]:
        label(x(k),y-10,str(k),8,'R',muted,'center')
        stroke(x(k),y-16,x(k),y-191,muted if k==0 else line,1. if k==0 else .6)
    for j,k in enumerate(keys):
        top=y-27-17.6*j
        val=summary['diferencias'][k]
        a,b=val['simultaneo']['aciertos']
        value=val['delta']['aciertos']['change']
        col=accent if a>0 else gold if value<0 else muted
        label(L+2,top-3,'Paso a '+k,9.5,'RB' if a>0 else 'R',col)
        stroke(x(a),top,x(b),top,col,2.1)
        c.setFillColor(col);c.circle(x(value),top,3.6,stroke=0,fill=1)
        label(W-L-2,top-3,f'{value:+d}',10,'RB',col,'right')
    label(L,y-207,'Punto = cambio absoluto de aciertos. Barra = intervalo simultáneo aproximado del 95 %.',9,'R',muted)
def plate(y):
    for j,(k,name) in enumerate([('y','Simulación inicial'),('origin','Estimación inicial'),('residual','A los 2,46 s')]):
        x=L+32+164*j
        mesh(x,y,demo[k],20.)
        label(x+49,y-116,name,9.1,'RB',muted,'center')

COLS = {1:[.61,.22,.17],2:[.19,.38,.43],4:[.14,.33,.53],6:[.32,.11,.12,.16,.11,.18],
        8:[.37,.12,.51],9:[.26,.12,.12,.13,.17,.20],11:[.45,.31,.24],
        12:[.40,.16,.15,.16,.13],13:[.16,.25,.16,.16,.27],15:[.22,.39,.39],16:[.22,.40,.38],
        18:[.23,.16,.19,.22,.20],20:[.18,.41,.41],23:[.33,.34,.33]}
def tab(n,rows,scale,serial):
    cols=COLS[n] if not serial else [.43,.18,.18,.21]
    size=(9.3 if n in [6,9,18] else 9.8)*scale
    names=[[v.strip() for v in row.strip('|').split('|')] for row in rows]
    a = [i for i,k in enumerate(names[1]) if k.endswith(':')]
    table=[]
    for j,fields in enumerate([names[0]]+names[2:]):
        assert len(fields)==len(cols)
        table.append([para(s,size,size*1.29,'RB' if not j else 'R',white if not j else txt,2 if i in a else 0)
                      for i,s in enumerate(fields)])
    st=[('BACKGROUND',(0,0),(-1,0),ink),('ROWBACKGROUNDS',(0,1),(-1,-1),[light,white]),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),5.7*scale),
        ('BOTTOMPADDING',(0,0),(-1,-1),5.7*scale),('LINEBELOW',(0,-1),(-1,-1),.45,line)]
    if n==6:
        st+= [('BACKGROUND',(0,-1),(-1,-1),pale)]
    return Table(table,colWidths=[D*f for f in cols],style=TableStyle(st))
def content(n,lines,scale=1.,draw=False):
    y=H-108
    i=serial=0
    while i<len(lines):
        v=lines[i]
        i+=1
        if not v:
            continue
        if v.startswith('{{'):
            if draw:
                (plate if v=='{{mapas}}' else chart)(y)
            y-=130 if v=='{{mapas}}' else 223
            continue
        note=v.startswith('> ')
        if v.startswith('|'):
            rows=[v]
            while i<len(lines) and lines[i].startswith('|'):
                rows.append(lines[i])
                i+=1
            a=tab(n,rows,scale,serial)
            serial+=1
        elif v.startswith('### '):
            y-=3*scale
            a=para(v[4:],13.5*scale,16.5*scale,'RB',accent)
        elif note:
            a=para(v[2:],11.1*scale,15.6*scale,'R',ink)
        else:
            a=para(v,11.3*scale,16.15*scale)
        h=a.wrap(D-(26 if note else 0),H)[1]
        y-=h+(22 if note else 0)
        if draw:
            if note:
                box(L,y,D,h+22,pale,4)
                box(L,y,3,h+22,accent)
            a.drawOn(c,L+(13 if note else 0),y+(11 if note else 0))
        y-=11*scale
    return y
def body():
    s=(HERE/'Tratado.md').read_text()
    s=s.split('\n## Referencias bibliográficas')[0]
    s=re.sub(r'<!--(efectos|mapas)-->.*',lambda m:'{{'+m[1]+'}}',s)
    s=re.sub(r'\[([PG]\d+)\]\(https?://[^)]+\)',r'[\1]',s)
    for item in s.split('\n## ')[1:]:
        head,*lines=item.splitlines()
        n,title=head.split(' · ',1)
        n=int(n)
        section='Qué se mide' if n<4 else 'Historia' if n<6 else 'Reanálisis' if n<10 else 'La huella' if n<14 else 'Evidencia externa' if n<18 else 'Pruebas y decisiones'
        base(n,title,section)
        scale=1.04
        while content(n,lines,scale)<50 and scale>.78:
            scale-=.01
        y=content(n,lines,scale,True)
        print(n,round(scale,2),round(y),flush=True)
        assert y>=49 and scale>.79
        c.showPage()
def biblio():
    groups=[('Estudios sobre el relleno capilar',['P'+str(k) for k in range(1,9)]),
            ('Medición y procesamiento óptico',['P'+str(k) for k in range(9,16)]),
            ('Implementaciones en GitHub',['G'+str(k) for k in range(1,12)])]
    for idx,(title,keys) in enumerate(groups):
        base(24+idx,title,'Referencias enlazadas')
        if idx==0:
            desc='Revisión dirigida a 17 de diciembre de 2026. Se buscó tiempo de relleno por video, variabilidad del observador y separación entre iluminación, movimiento y señales de tejido. Los títulos llevan a la ficha o publicación. Los DOI enlazan al original.'
        elif idx==1:
            desc='Los resultados en pulso facial, extracción de brillo y supervisión clínica no estiman directamente el rendimiento de Capilar. La referencia P13 es una prepublicación. P15 permite contrastar qué se describe en el suplemento de P6.'
        else:
            desc='Se revisaron archivos y valores de configuración. Los títulos enlazan a las líneas consultadas. Se muestra el prefijo SHA del contenido para identificar cambios en cada archivo. G11 es documentación del proyecto.'
        p=para(desc,10.4,14.7,color=muted)
        y=H-112-p.wrap(D,H)[1]
        p.drawOn(c,L,y)
        y-=20
        for k in keys:
            r=refs[k]
            t=r['title']
            if idx==2:
                t=t.replace('neural_methods/model/','').replace('unsupervised_methods/methods/','')
            text='<link href="'+clean(r['url'])+'" color="#006D64">'+clean(t)+'</link>'
            a=para(text,10.4 if idx==2 else 10.8,13.9,'RB',raw=True)
            h=a.wrap(D-42,H)[1]
            stroke(L,y,W-L,y)
            y-=10
            label(L,y-10,k,10.5,'RB',ink)
            a.drawOn(c,L+42,y-h)
            y-=h+3
            if idx==2:
                q='SHA de archivo  '+r['blob'][:14]
            else:
                q=clean(r['author'])+' · '+str(r['year'])
                if r.get('doi'):
                    q+='   /   <link href="https://doi.org/'+r['doi']+'">'+r['doi']+'</link>'
            b=para(q,9.4,12.7,color=muted,raw=True)
            y-=b.wrap(D-42,H)[1]
            b.drawOn(c,L+42,y)
            y-=10 if idx==2 else 14
        print('ref',idx,round(y))
        assert y>52
        c.showPage()
def markdown():
    t=(HERE/'Tratado.md').read_text().replace('{{mapas}}','Los mapas de ejemplo están en Explorar.html.').replace('{{efectos}}','Consúltese Trayectoria.csv para las bandas de cada etapa.')
    if '## Referencias bibliográficas' in t:
        (OUT/'Tratado.md').write_text(t)
        return
    t=re.sub(r'\[([PG]\d+)\]',lambda m:'['+m[1]+']('+refs[m[1]]['url']+')',t)
    t+='\n## Referencias bibliográficas y código\n\n'
    for k in ['P'+str(i) for i in range(1,16)]+['G'+str(i) for i in range(1,12)]:
        r=refs[k]
        tag=r['author']+' ('+str(r['year'])+')' if 'author' in r else 'Archivo '+r['blob']
        t+=f"- {k} · [{r['title']}]({r['url']}) · {tag}\n"
    (OUT/'Tratado.md').write_text(t)

if __name__=='__main__':
    cover()
    body()
    biblio()
    c.save()
    markdown()
