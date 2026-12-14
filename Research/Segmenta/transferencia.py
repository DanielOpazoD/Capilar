"""Nuevas marcas congeladas después del ajuste y antes de la predicción en estos instantes.
Mismos dos vídeos. No atribuir independencia por sujeto."""
from pathlib import Path
import json,sys,subprocess,os,csv,math
sys.path.insert(0,'Research/Optica')
from anotaciones import inside
data={
'im':{2.70:[(955,284),(1096,353)],3.40:[(946,281),(1085,350)],5:[(933,278),(1069,349)],7:[(937,287),(1073,356)],
 9:[(947,294),(1082,367)],11:[(952,295),(1089,371)],13:[(944,296),(1080,375)],15.90:[(943,306),(1075,384)]},
'al':{.75:[(40,132),(22,153),(30,166),(52,192)],2.70:[(48,126),(34,143),(38,159),(58,189)],
 13.40:[(75,130),(60,165),(64,190),(94,222)],14.50:[(56,115),(37,158),(38,189),(75,226)],
 17.50:[(19,99),None,None,(41,194)],18.50:[(34,106),(18,147),(21,170),(56,203)],
 19.50:[(18,105),None,None,(40,200)],30.50:[(88,92),(70,127),(72,154),(106,193)],
 32.50:[(76,98),(56,136),(58,159),(92,196)],34.50:[(67,97),(46,136),(49,158),(80,195)]}}
def main(binary,folder,im,al):
 dest=Path(folder);dest.mkdir(parents=True,exist_ok=True);rows=[]
 for k,f,w,h,idx,radius in [('im',im,1920,1080,3,30),('al',al,360,272,2,10)]:
  ts=sorted(set(round(t+d,2) for t in data[k]for d in [-.2,0,.2]))
  v=subprocess.check_output([binary,f],env=dict(os.environ,INSTANTS=','.join(map(str,ts))))
  (dest/(k+'.jsonl')).write_bytes(v)
  items=json.loads(v)['regions']
  for t,pts in data[k].items():
   for i,point in enumerate(pts,idx):
    if not point:continue
    x,y=point
    sel=[a for a in items if a['digit']==i and abs(a['t']-t)<.04]
    r=sel[0]if len(sel)==1 else None
    cx=r['x']*w if r else 0;cy=r['y']*h if r else 0
    dist=math.hypot(cx-x,cy-y)
    rows.append(dict(fuente=k,t_s=t,dedo=i,x=x,y=y,ancho=w,alto=h,umbral_px=radius,localizado=int(bool(r)),correcto=int(bool(r and dist<=radius)),dentro=int(bool(r and inside(x/w,y/h,r['contour']))),otra_punta=int(bool(r and any(p and j!=i and math.hypot(cx-p[0],cy-p[1])<dist for j,p in enumerate(pts,idx)))),red=int(bool(r and r.get('learned'))),error=round(dist,3)if r else ''))
  z=[a for a in rows if a['fuente']==k]
  print(k,len(z),{key:sum(a[key]for a in z)for key in ['localizado','correcto','dentro','otra_punta','red']},flush=True)
 with (dest/'extra.csv').open('w')as fp:
  wr=csv.DictWriter(fp,list(rows[0]));wr.writeheader();wr.writerows(rows)
if __name__=='__main__':main(*sys.argv[1:])
