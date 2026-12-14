"""Mismo generador de manos, sobre fondos claros con gradiente. Ejecutar desde la raíz."""
from pathlib import Path
import sys
# Sustituciones verificadas para no mantener dos copias del renderizador.
file=Path('Research/Precision/manos.py')
s=file.read_text()
def change(old,new):
 global s
 assert s.count(old)==1
 s=s.replace(old,new)
change(' base=bg*(1-mask)+face*mask',""" # Los fondos de tono frío y las paredes marfil conservan su textura.
 light=[(188,209,229),(240,239,231),(169,194,173),(219,210,196)]
 canvas=np.array(light[seed%4],dtype=np.float32)
 bg=canvas[None,None,:]*(.89+.10*Y[:,:,None]/h+.01*np.cos(.1*X[:,:,None]))+bg-bg.mean(axis=(0,1))
 base=bg*(1-mask)+face*mask""")
a=s.index('pos=['); b=s.index('def render(')
s=s[:a]+"""pos=['basal','doble_campo','tres_dedos','dedo_derecha','oscuro','vecino']
neg=['sin_palidez','flash_color','doble_flash','dos_dedos','otro_dedo','una_dorsal','desincronizado','vecino_cambia','doble_asimetrico','luz_puntual']
"""+s[b:]
exec(compile(s,str(file),'exec'),globals())
