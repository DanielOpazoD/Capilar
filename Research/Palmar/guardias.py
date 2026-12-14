"""Controles adicionales de desarrollo. Sin acceso a los datos del ensayo final."""
from pathlib import Path
import sys
sys.path.insert(0,'Research/Pulp')
import sim
if __name__=='__main__':
 assert not Path('build/guardias').exists()
 kinds=['flash_color','destello','artefacto_azul','luz_local','desplazamiento','vecino_cambia','guante_sin_palidez','otro_dedo','parcial','dos_pulsos','dedo_distinto','guante_lateral','guante_estatico','una_dorsal','dos_dedos','solo_unas','lado','camara','operador_claro','sin_palidez']
 assert set(kinds)<=set(sim.neg)
 sim.pos=[];sim.neg=kinds
 sim.main('guardias',58005113,25)
