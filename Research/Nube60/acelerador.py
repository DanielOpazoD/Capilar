"""Entrenamiento por lotes para CUDA y Metal. Requiere los cinco pliegues numéricos de Nube60."""
from hashlib import sha256
import json
import os
from pathlib import Path
import time
import numpy as np
import torch
from torch.nn import functional as fn

VIEWS = ('relojes', 'contexto', 'pulpejo', 'conjunto', 'cambios',
         'zonas_relojes', 'gradiente_contexto', 'optica_contexto')
VARIANTS = ('distribucion', 'ventana')
SEEDS, STEPS, BATCH = 4, 64, 512
N = len(VIEWS) * len(VARIANTS) * SEEDS
AXIS = np.linspace(-3., 3., 41, dtype='f')
HERE = Path(__file__).resolve().parent
BANK = 'e90b38512db492337c3583f6aaf8287c43cf623c6259b253293015dece9e3b41'


def load_bank(root):
    m = json.loads((root/'manifest.json').read_text())
    canonical = json.dumps({k:v for k,v in m.items() if k!='id'}, sort_keys=True)
    if sha256(canonical.encode()).hexdigest() != BANK or m['id'] != BANK:
        raise ValueError('Banco modificado.')
    data = []
    for fold in range(5):
        p = root/f'datos-{fold}.npz'
        if sha256(p.read_bytes()).hexdigest() != m['files'][p.name]:
            raise ValueError('Entrada equivocada.')
        with np.load(p, allow_pickle=False) as f:
            data.append({k:f[k] for k in ('a','f','base','t90','event','prior')})
    return data


def stack(parts):
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}


def inputs(a, f):
    # La misma representación se calcula al entrenar y al leer un nuevo vídeo.
    if a.shape[1:] != (46,27) or f.shape != (len(a),265):
        raise ValueError('Dimensiones distintas del contrato de Capilar 60.')
    x = np.zeros((len(VIEWS),len(a),896), dtype='f')
    x[[0,5],:,:30] = f[:,:30]
    x[[1,3,4,6,7],:,:265] = f
    avg = (a[:,::2] + a[:,1::2]) * .5
    diff = a[:,1::2] - a[:,::2]
    for j, v in ((2,avg), (3,avg), (4,diff), (5,avg[:,:,[2,3,8,9,10,11,12,13,16,17,22,23]]),
                 (6,a[:,:,[2,3,13,19,20,21,22,23]]), (7,avg[:,:,2:24])):
        y = v.reshape(len(a),-1)
        x[j,:,265:265+y.shape[1]] = y
    if not np.isfinite(x).all():
        raise ValueError('Entrada no finita.')
    return x


def parameters(rng, device, width):
    params = []
    # Compartir las inicializaciones entre vistas y objetivos, no sus gradientes.
    for a,b in ((896,width), (width,width//2), (width//2,42)):
        w = rng.standard_normal((SEEDS,a,b),dtype='f') * np.float32((1.7/a)**.5)
        w = np.tile(w,(N//SEEDS,1,1))
        params.extend([torch.nn.Parameter(torch.as_tensor(w,device=device)),
                       torch.nn.Parameter(torch.zeros(N,1,b,device=device))])
    return params


def network(x, params):
    for j in range(0,6,2):
        x = torch.bmm(x,params[j]) + params[j+1]
        if j < 4:
            x = fn.silu(x)
    return x


def targets(train):
    # Los casos sin cruce aportan solamente a la tarea de detección de cruce.
    offset = train['t90'] - train['base']
    dist = np.abs(offset[:,None].clip(-3,3) - AXIS)
    y = np.exp(-.5*(dist/.21)**2)
    y /= y.sum(1,keepdims=True)
    return np.c_[y, (dist<.50), train['event'], 1.+.6*train['prior']].astype('f')


def objective(z, labels, weight):
    lp = z[:,:,:41].log_softmax(-1)
    ce = -(lp*labels[:,:41]).sum(-1)
    mass = (lp.exp()*labels[:,41:82]).sum(-1)
    loss = ce - weight*torch.log(.001+mass)
    yes = labels[:,82]
    binary = fn.softplus(z[:,:,41]) - yes*z[:,:,41]
    timing = (loss*yes*labels[:,83]).sum(1) / (1.+yes.sum())
    return (timing + .48*binary.mean(1)).sum()


def sync(device):
    if device=='cuda':
        torch.cuda.synchronize()
    elif device=='mps':
        torch.mps.synchronize()


def train_model(data, device, epochs=STEPS, width=192):
    rng = np.random.default_rng(606171)
    x = inputs(data['a'],data['f'])
    mu = x.mean(1,keepdims=True,dtype='d').astype('f')
    sd = x.std(1,keepdims=True,dtype='d').clip(.0001).astype('f')
    x = torch.as_tensor(np.clip((x-mu)/sd,-5.,5.),device=device)
    y = torch.as_tensor(targets(data),device=device)
    params = parameters(rng,device,width)
    opt = torch.optim.AdamW(params,lr=.002,weight_decay=.025,foreach=False)
    w = torch.as_tensor(np.tile(np.repeat([0.,.8],SEEDS),len(VIEWS)).astype('f')[:,None],device=device)
    views = torch.arange(N,device=device,dtype=torch.int32) // (2*SEEDS)
    sync(device)
    start = time.perf_counter()
    times = []
    for ep in range(epochs):
        opt.param_groups[0]['lr'] = .00015 + .00185*(1.+np.cos(np.pi*ep/epochs))*.5
        ids = torch.as_tensor(rng.permutation(len(data['base'])).astype('int32'),device=device)
        for idx in ids.split(BATCH):
            a = torch.index_select(x,1,idx)
            z = network(torch.index_select(a,0,views),params)
            loss = objective(z,torch.index_select(y,0,idx),w)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
        if ep in (0,3,15,31,epochs-1):
            sync(device)
            times.append([ep+1,time.perf_counter()-start])
            if not np.isfinite(loss.detach().item()):
                raise ArithmeticError('Pérdida no finita')
            print('Épocas',ep+1,round(times[-1][1],3),flush=True)
    return params, mu, sd, times


def infer(a,f,mu,sd,params,device):
    x = inputs(a,f)
    x = torch.as_tensor(np.clip((x-mu)/sd,-5.,5.),device=device)
    view = torch.arange(N,device=device,dtype=torch.int32)//(2*SEEDS)
    out = []
    with torch.no_grad():
        for b in x.split(256,dim=1):
            z = network(torch.index_select(b,0,view),params)
            pred = torch.cat((z[:,:,:41].softmax(-1),z[:,:,41:].sigmoid()),dim=-1)
            out.append(pred.cpu().numpy())
    p = np.concatenate(out,axis=1)
    if not np.isfinite(p).all():
        raise ValueError('Predicción no finita')
    return p.reshape(N//SEEDS,SEEDS,len(a),42).mean(1)

WIDTHS = (96,192,384)
OUTER = (4,0,1,2,3)


def correction(prob):
    # Mediana interpolada, idéntica a la del trabajador de Capilar 60.
    dist = prob[...,:41]
    cdf = dist.cumsum(-1)
    k = np.minimum((cdf < .5).sum(-1),40)
    pick = lambda x: np.take_along_axis(x,k[...,None],axis=-1)[...,0]
    return AXIS[k] + .15*((.5-pick(cdf))/pick(dist).clip(1e-5)+.5)


def measure(d, delta):
    good = (d['event']==1) & (d['prior']==1)
    estimate = d['base'] + delta
    ok = np.where((estimate>0.) & (estimate<=10.),estimate,d['base'])
    err = abs(ok[good]-d['t90'][good])
    return dict(n=int(good.sum()),hits=int((err<.5).sum()),mae=float(err.mean()),
                ae=float(err.sum()),fp=int(((d['prior']==1)&(d['event']==0)).sum()))


def rank(sc):
    return sc['hits']/sc['n'] - .25*sc['mae']


def candidates(val, probs, width):
    for j, p in enumerate(probs):
        dev = correction(p)
        view = VIEWS[j//len(VARIANTS)]
        loss = VARIANTS[j%len(VARIANTS)]
        for fraction in (.5,1.):
            yield dict(width=width,idx=j,view=view,loss=loss,fraction=fraction,
                       performance=measure(val, fraction*dev))


def fixed_model(a,f,bundle):
    if float(bundle['fraction']) == 0.:
        return np.zeros(len(f))
    i = int(bundle['view'])
    x = inputs(a,f)[i]
    x = np.clip((x-bundle['mu'])/bundle['sd'],-5.,5.)
    p = [torch.as_tensor(bundle[f'p{j}']) for j in range(6)]
    with torch.no_grad():
        z = network(torch.as_tensor(x)[None].expand(SEEDS,-1,-1),p)
        prob = z[:,:,:41].softmax(-1).mean(0).numpy()
    return float(bundle['fraction'])*correction(prob)


def save_candidate(params, mu, sd, pick):
    j = pick['idx']
    k = j // len(VARIANTS)
    return dict(view=np.int32(k),fraction=np.float32(pick['fraction']),
                mu=mu[k],sd=sd[k],**{f'p{i}':v[j*SEEDS:(j+1)*SEEDS].detach().cpu().numpy().copy()
                                     for i,v in enumerate(params)})


def sweep(data, device, output, widths=WIDTHS, outer=OUTER, epochs=STEPS):
    results = []
    for test in outer:
        valid = (test-1)%5
        training = [i for i in range(5) if i not in (valid,test)]
        tr = stack([data[i] for i in training])
        va = data[valid]
        pool = []
        clocks = []
        best = dict(width=0,view='original',fraction=0.,performance=measure(va,0.))
        chosen = dict(fraction=np.float32(0.))
        for width in widths:
            print('Pliegues',training,'selección',valid,'ancho',width,flush=True)
            p,mu,sd,timings = train_model(tr,device,epochs,width)
            probabilities = infer(va['a'],va['f'],mu,sd,p,device)
            scores = list(candidates(va,probabilities,width))
            pool.extend(scores)
            current = max(scores,key=lambda x:rank(x['performance']))
            if rank(current['performance'])>rank(best['performance']):
                chosen = save_candidate(p,mu,sd,current)
                best = current
            clocks.append(dict(width=width,epochs_s=timings))
            del p
        # Bloquear el ajuste antes de consultar el pliegue de contraste.
        if test==4:
            np.savez_compressed(output/'red.npz',**chosen)
        te = data[test]
        pred = fixed_model(te['a'],te['f'],chosen)
        prior = measure(te,0.)
        after = measure(te,pred)
        results.append(dict(train=training,selection=valid,test=test,choice=best,prior=prior,
                            trained=after,timings=clocks,
                            views={v:max((s for s in pool if s['view']==v),
                                         key=lambda s:rank(s['performance'])) for v in VIEWS}))
        print('Completado',test,prior['hits'],after['hits'],flush=True)
    return results


def train(root, output, device):
    if device not in ('mps','cuda'):
        raise ValueError('El piloto exige GPU.')
    torch.set_num_threads(1)
    torch.set_float32_matmul_precision('highest')
    start = time.perf_counter()
    data = load_bank(root)
    name = torch.cuda.get_device_name(0) if device=='cuda' else 'Metal'
    print('Acelerador',name,torch.__version__,flush=True)
    output.mkdir(parents=True,exist_ok=True)
    runs = sweep(data,device,output)
    elapsed = time.perf_counter()-start
    report = dict(device=name,torch=str(torch.__version__),numpy=np.__version__,
                  cuda=torch.version.cuda,script=sha256(Path(__file__).read_bytes()).hexdigest(),
                  bank=BANK,models=N*len(WIDTHS)*len(OUTER),epochs=STEPS,batch=BATCH,
                  wall_s=elapsed,training_s=sum(t['epochs_s'][-1][1] for r in runs for t in r['timings']),
                  weights=sha256((output/'red.npz').read_bytes()).hexdigest(),folds=runs)
    (output/'entrenamiento.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    return report


if __name__=='__main__':
    if os.getenv('CLOUD_RUN_JOB'):
        if int(os.environ['CLOUD_RUN_TASK_COUNT'])!=1:
            raise ValueError('Se permite solo una tarea de entrenamiento.')
        from google.cloud import storage
        dest = Path('/tmp/ensayo')
        report = train(HERE,dest,'cuda')
        bucket = storage.Client(project=os.environ['PILOTO_PROYECTO']).bucket(os.environ['PILOTO_SALIDA'])
        for file in ('red.npz','entrenamiento.json'):
            bucket.blob('resultado/'+file).upload_from_filename(str(dest/file),if_generation_match=0)
    else:
        from comparar import BASE, FOLDER
        report = train(FOLDER,BASE/'metal','mps')
    print('Redes',report['models'],'tiempo',report['wall_s'],flush=True)
