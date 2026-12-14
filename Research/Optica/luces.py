"""Prueba de estrés que sobrerrepresenta los destellos coloreados."""
import sys
sys.path.insert(0,'Research/Precision')
import manos
if __name__=='__main__':
 manos.pos=['basal','doble_campo']
 manos.neg=['flash_color','doble_flash']
 out,seed,count=sys.argv[1:]
 if (manos.Path('build')/out).exists():raise ValueError(out)
 manos.main(out,int(seed),int(count))
