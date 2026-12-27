from generar import generate,plan,replace

def high():
    tasks=[]
    base=plan('prueba',3831000041)
    for kind,count in [('completo',160),('control',80),('corte',40)]:
        sample=[t for _,_,t in base if t.kind==kind][:count]
        for i,t in enumerate(sample):
            if kind=='completo':
                t=replace(t,crf=8,light='fija',noise=0,gain=1.2,motion=0,patch=False,
                          family='simple' if i%4<2 else t.family)
            tasks.append(('alta',len(tasks),replace(t,rate=50 if i%2==0 else 60)))
    return tasks

if __name__=='__main__':generate('alta',high())
