"""Centros manuales aproximados, separados totalmente del detector. La segunda
serie se dejó aparte antes de calcular las predicciones de esos fotogramas."""
from pathlib import Path
import math,sys,json,statistics,csv
# Número de dedo 2 índice, 3 medio, 4 anular y 5 meñique.
# Allen se anotó a mitad de la resolución original. Se excluyen puntas cortadas.
allen={2:[(46,128),(27,148),(37,162),(55,189)],14:[(69,119),(53,158),(54,185),(87,220)],
18:[(42,96),(24,138),(28,161),(62,194)],22:[(14,91),None,None,(34,186)],
30:[(78,89),(60,125),(62,153),(95,191)],34:[(67,98),(47,137),(49,160),(83,195)],
15:[(34,118),(14,162),(14,194),(54,232)],16:[None,None,None,(30,202)],
20:[(15,108),None,None,(37,203)],31:[(87,80),(68,119),(69,144),(102,180)],
32:[(80,99),(60,137),(63,162),(94,194)],35:[(62,96),(42,135),(44,160),(76,192)]}
# Suplemento de I-MICRO a resolución nativa. Se anotan únicamente el
# dedo comprimido y un dedo adyacente. La primera serie se hereda de 2.1.3.
im={11.5:[(950,300),(1083,369)],12.1:[(949,296),(1083,373)],12.6:[(942,298),(1080,374)],
13.5:[(939,296),(1079,374)],14:[(939,295),(1079,377)],16.4:[(937,296),(1072,377)],
1.5:[(965,282),(1099,356)],4:[(939,287),(1079,364)],6:[(935,275),(1072,350)],
8:[(940,289),(1076,363)],10:[(947,298),(1078,369)],15:[(942,309),(1078,384)]}
def inside(x,y,points):
 c=False
 for (x1,y1),(x2,y2) in zip(points,points[1:]+points[:1]):
  if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
 return c
def review(folder,second):
 rows=[]
 for name,data,w,h,index in [('im',im,1920,1080,3),('al',allen,360,272,2)]:
  fn=folder/(name+('2' if second else '')+'.jsonl')
  pred=json.loads(fn.read_text())['regions']
  for t,sample in (list(data.items())[6:] if second else list(data.items())[:6]):
   for i,pt in enumerate(sample,index):
    if not pt:continue
    x,y=pt
    values=[r for r in pred if r['digit']==i and abs(t-r['t'])<=.04]
    r=values[0] if len(values)==1 else None
    cx=r['x']*w if r else 0;cy=r['y']*h if r else 0
    delta=math.hypot(x-cx,y-cy)
    radius=30 if name=='im' else 10
    hit=bool(r and delta<=radius)
    contour=r and inside(x/w,y/h,r['contour'])
    rows.append(dict(fuente='IMICRO1' if name=='im' else 'Allen',serie='adicional' if second else 'desarrollo',t_s=t,dedo=i,ancho=w,alto=h,x_manual=x,y_manual=y,tolerancia_px=radius,unico=int(bool(r)),centro_cercano=int(hit),anotacion_dentro=int(bool(contour)),x_auto=round(cx,2)if r else '',y_auto=round(cy,2)if r else '',error_px=round(delta,2)if r else '',error_semilla_px=round(math.hypot(r['seed'][0]*w-x,r['seed'][1]*h-y),2)if r else '',error_otra_punta=int(bool(r) and any(s and j!=i and math.hypot(s[0]-cx,s[1]-cy)<delta for j,s in enumerate(sample,index)))))
 return rows
def report(rows):
 for name in ['IMICRO1','Allen']:
  for stage in ['desarrollo','adicional','ambas']:
   for ix in ([3,4,0] if name=='IMICRO1' else [0]):
    z=[x for x in rows if x['fuente']==name and (x['serie']==stage or stage=='ambas') and (ix==0 or x['dedo']==ix)]
    if not z:continue
    def med(k):
     v=[x[k]for x in z if x[k]!=''];return round(statistics.median(v),2)if v else None
    print(name,stage,ix,'objetivos',len(z),'marcados, cercanos, dentro, confusiones',*[sum(x[k]for x in z)for k in ['unico','centro_cercano','anotacion_dentro','error_otra_punta']],'mediana semilla, refinada',med('error_semilla_px'),med('error_px'))
if __name__=='__main__':
 folder=Path(sys.argv[1])
 rows=review(folder,False)
 if (folder/'im2.jsonl').exists():rows+=review(folder,True)
 with (folder/'localizacion.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
 report(rows)
