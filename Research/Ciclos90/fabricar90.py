"""Generar el ejecutable autocontenido que recibe cada trabajo GPU."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build(k):
    dest = ROOT / f"r{k}"
    original = (ROOT.parent / "Optica83/entrenar83.py").read_text()
    header = original[: original.index("def prepare")]
    init = original[original.index("def train(") : original.index("    m = Net(")]
    main = original[original.index("def assign") :]
    s = (
        header
        + """def prepare(device,root):
    data={}
    with np.load(root/'banco83.npz',allow_pickle=False) as f:
        for group in ['entrena','verifica']:
            a,b=f[group+'_x'],f[group+'_label']
            assert len(a)==len(b) and a.shape[1]==38 and np.isfinite(a).all() and np.isfinite(b).all()
            data[group]=[torch.tensor(x,dtype=torch.float32,device=device) for x in (a,b)]
    return data

"""
        + init
        + """    x,y=data['entrena']
    model=Net(index).to(device)
    opt=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.01,fused=device=='cuda')
    sched=torch.optim.lr_scheduler.OneCycleLR(opt,max_lr=.0016,total_steps=steps,pct_start=.11)
    history=[];best=float('inf');running=[]
    for i in range(1,steps+1):
        opt.zero_grad(set_to_none=True)
        score=loss(model,*draw(x,y,batch))
        score.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
        opt.step()
        sched.step()
        running.append(score.detach())
        if i==1 or i%100==0 or i==steps or (i%20==0 and time.monotonic()-start>limit):
            model.eval()
            with torch.inference_mode():
                value=loss(model,*data['verifica']).item()
            model.train()
            average=torch.stack(running).mean().item()
            running=[]
            assert np.isfinite(value+average)
            if value<best:
                selected=i
                best=value
                state={k:v.detach().cpu().numpy().copy() for k,v in model.state_dict().items()}
            history.append(dict(step=i,seconds=time.monotonic()-start,loss=average,verification=value))
            if time.monotonic()-start>limit:break
    return state,dict(index=index,channels=x.shape[2],family=index//3,parameters=sum(p.numel() for p in model.parameters()),history=history,steps=i,selected=selected,batch=batch,examples=batch*i,train=len(x),validation=len(data['verifica'][0]))

"""
        + main
    )
    s = (
        s.replace("83.py", str(k) + ".py")
        .replace("red83 import", f"red{k} import")
        .replace("banco83.npz", f"banco{k}.npz")
        .replace("830343", str(k * 10000 + 343))
        .replace("steps=4800, batch=80", "steps=3000, batch=96")
    )
    (dest / f"entrenar{k}.py").write_text(s)


if __name__ == "__main__":
    build(int(sys.argv[1]))
