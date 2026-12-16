"""400 escenas distintas más pequeñas con y sin pausas artificiales."""
from generar import *
REPLICA=4021000041

def replica():
    rng=random.Random(REPLICA+31)
    # Elegir una de cada dos escenas dentro de cada clase y familia.
    seen={}
    i=0
    for _,_,b in plan('prueba',REPLICA):
        key=b.kind,b.family
        seen[key]=seen.get(key,0)+1
        if seen[key]%2==0:continue
        if rng.random()<.5:
            b=replace(b,light='fija',noise=0,motion=0,crf=rng.choice([7,10,13,16]),gain=rng.choice([.90,1.1,1.25]))
        yield 'original',i,replace(b,repeat=rng.choice([0,0,0,.10,.20]),variant='nativa1')
        i+=1

if __name__=='__main__':generate('original',list(replica()))
