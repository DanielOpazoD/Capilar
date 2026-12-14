"""Análisis local de controles, sin incorporar originales ni direcciones personales al paquete."""
import sys,json,csv,hashlib,os,shutil
from pathlib import Path
def digest(file):
 h=hashlib.sha256()
 with open(file,'rb')as f:
  for data in iter(lambda:f.read(1<<20),b''):h.update(data)
 return h.hexdigest()
def write(f,rows):
 with f.open('w',encoding='utf-8-sig',newline='') as stream:
  w=csv.DictWriter(stream,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(file):return list(csv.DictReader(open(file,encoding='utf-8-sig')))
def load(file):return {r['id']:r for r in map(json.loads,open(file))}
def public(d,base):
 old=read(base);result=load(d/'publicos.jsonl');rows=[]
 paths={Path(s).stem:Path(s)for s in Path('build/publicos.list').read_text().splitlines()if s}
 assert len(paths)==len(result)==len(old)==76
 for r in old:
  key=r['id'] if not r['id'].startswith('IMICRO')else'13063_2020_4549_MOESM'+r['id'][-1]+'_ESM'
  assert digest(paths[key])==(r['sha256_adaptado'] or r['sha256']),key
  z=result[key]
  rows.append(dict(id=r['id'],sitio=r['sitio'],revision=r['revision'],tiempo_214=r['tiempo_214'],tiempo_215=z.get('seconds',''),motivo_214=r['motivo_214'],motivo_215=z.get('reason',''),fuente=r['fuente'],original=r['sha256'],adaptacion=r['adaptacion'],adaptado=r['sha256_adaptado']))
 print('públicos',len(rows),'huellas únicas',len({v['original']for v in rows}),'lecturas',sum(r['tiempo_215']!=''for r in rows))
 write(d/'controles.csv',rows)
def private(d,ref,dest):
 os.umask(0o077)
 loc=d/'local';rows=[];dest.mkdir(parents=True,exist_ok=True)
 origin=next(iter(load(loc/'privado.jsonl').values()))
 assert abs(origin['seconds']-next(iter(load(ref/'privado.jsonl').values()))['seconds'])<1e-6
 shutil.copyfile(loc/'detalle.csv',dest/'Retirada-y-color.csv')
 for tag in ['pose','variantes','retos','triple','luz']:
  a=load(ref/(tag+'.jsonl'));b=load(loc/(tag+'.jsonl'));assert a.keys()==b.keys()
  for k,v in b.items():
   neg=(tag=="luz" and k.endswith("_vecino")) or tag in ['retos','triple','luz'] and k.endswith(('_dos_retiradas','_sin_retorno','_inmovil','_solo_vecino','_simultaneos','_doble','_quieto','_lateral'))
   row=dict(serie=tag,variante=k,control=int(neg))
   for ver,q in [('214',a[k]),('215',v)]:
    row['tiempo_'+ver]=q.get('seconds','');row['inicio_'+ver]=q.get('onset','');row['motivo_'+ver]=q.get('reason','')
   row['banda_objetivo']=''
   if tag in ('retos','luz','triple') and not neg and 'seconds'in v:
    m=k.split('_')[-1]
    if tag=='luz':n,pos={'uno':(1,0),'dos':(2,1),'trio':(3,1)}[m]
    elif tag=='triple':n,pos=3,int(k[0])
    else:n,pos={'uno':(1,0),'vecino':(2,0),'derecho':(2,1)}[m]
    row['banda_objetivo']=int(all(int(x*n)==pos for _,x,*_ in v['coords']))
   rows.append(row)
  z=[r for r in rows if r['serie']==tag]
  print(tag,len(z),sum(v['control']for v in z),[(sum(v['tiempo_'+key]!=''for v in z),sum(v['tiempo_'+key]!=''and v['control']for v in z))for key in ['214','215']],sum(x['tiempo_214']!=x['tiempo_215']for x in z))
 print('variantes',len(rows),'cambios',[(x['serie'],x['variante'])for x in rows if x['tiempo_214']!=x['tiempo_215']][:10])
 write(dest/'Variantes-locales.csv',rows)
if __name__=='__main__':
 d=Path(sys.argv[1])
 if sys.argv[2]=='public':public(d,Path(sys.argv[3]))
 else:private(d,Path(sys.argv[3]),Path(sys.argv[4]))
