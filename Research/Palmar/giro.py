"""Orientaciones de presentación equilibradas por escena sin cambiar los píxeles codificados."""
from pathlib import Path
import csv, subprocess, random, sys, concurrent.futures
name=sys.argv[1]
target=Path('build')/name
source=target.with_suffix('.csv')
if target.is_symlink() or not target.is_dir():raise ValueError('Directorio inválido')
with source.open() as f: rows=list(csv.DictReader(f))
if 'ccw' in rows[0]:raise ValueError('Este lote ya tiene rotaciones')
rng=random.Random(450657)
for scene in sorted({r['scene'] for r in rows}):
 sub=[r for r in rows if r['scene']==scene]
 assert len(sub)%4==0
 rng.shuffle(sub)
 for i,r in enumerate(sub):r['ccw']=(i%4)*90
def apply(r):
 f=target/(r['id']+'.mp4');tmp=f.with_suffix('.tmp.mp4')
 if not r['ccw']:return
 subprocess.run(['ffmpeg','-nostdin','-v','error','-display_rotation',str(r['ccw']),'-i',str(f),'-map','0:v:0','-c','copy','-y',str(tmp)],check=True)
 tmp.replace(f)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(apply,rows))
with source.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
