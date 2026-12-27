import hashlib, json, os, time
from pathlib import Path
import numpy as np
import torch
from red82 import Net, draw, loss


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare(device, root):
    data = {}
    with np.load(root / "banco82.npz", allow_pickle=False) as f:
        for g, n in [("entrena", 7600), ("verifica", 1000)]:
            x, y = f[g + "_x"], f[g + "_label"]
            assert x.shape == (n, 39, 15, 4) and y.shape == (n, 3)
            assert np.isfinite(x).all() and np.isfinite(y).all()
            assert (y[:, 1].reshape(-1, 10)[:, :4] == [1, 0, 1, 0]).all()
            data[g] = [torch.from_numpy(a).to(device).float() for a in (x, y)]
    return data


def train(index, data, device, steps=4800, batch=80, limit=175.0):
    start = time.monotonic()
    torch.manual_seed(820343 + index % 3)
    m = Net(index).to(device)
    optimizer = torch.optim.AdamW(
        m.parameters(), lr=0.00060, weight_decay=0.013, fused=device == "cuda"
    )
    sched = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.00060, total_steps=steps, pct_start=0.12
    )
    best = float("inf")
    history = []
    running = []
    for i in range(1, steps + 1):
        optimizer.zero_grad(set_to_none=True)
        v = loss(m, *draw(data["entrena"], batch))
        v.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        optimizer.step()
        sched.step()
        running.append(v.detach())
        if (
            i in (1, 100, steps)
            or i % 120 == 0
            or (i % 20 == 0 and time.monotonic() - start > limit)
        ):
            m.eval()
            with torch.inference_mode():
                batches = zip(*(a.split(100) for a in data["verifica"]), strict=True)
                score = torch.stack([loss(m, *p) for p in batches]).mean().item()
            m.train()
            mean = torch.stack(running).mean().item()
            running = []
            assert np.isfinite(score + mean)
            if score < best:
                best = score
                selected = i
                state = {
                    k: w.detach().cpu().numpy().copy()
                    for k, w in m.state_dict().items()
                }
            history.append(
                dict(
                    step=i,
                    seconds=time.monotonic() - start,
                    loss=mean,
                    verification=score,
                )
            )
            if time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        channels=m.k,
        family=m.family,
        invariant=m.invariant,
        specialist=m.specialist,
        parameters=sum(v.numel() for v in m.parameters()),
        history=history,
        steps=i,
        selected=selected,
        batch=batch,
        examples=batch * i,
        train=len(data["entrena"][0]),
        validation=len(data["verifica"][0]),
    )


def assign(group, worker):
    assert group in range(2) and worker in range(3)
    first = group * 3 + worker
    return [first, first + 6]


def main():
    from google.cloud import storage

    start = time.monotonic()
    root = Path(__file__).parent
    assert torch.cuda.is_available()
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("highest")
    group = int(os.environ["GRUPO"])
    worker = int(os.environ["CLOUD_RUN_TASK_INDEX"])
    indexes = assign(group, worker)
    store = storage.Client(project=os.environ["PILOTO_PROYECTO"]).bucket(
        os.environ["PILOTO_SALIDA"]
    )
    sources = {
        k: sha(root / f)
        for k, f in [
            ("program", "entrenar82.py"),
            ("model", "red82.py"),
            ("input", "banco82.npz"),
        ]
    }
    data = prepare("cuda", root)
    for index in indexes:
        fit(index, group, worker, store, data, sources, start)


def fit(index, group, worker, store, data, sources, start):
    store.blob(f"resultado/listo{index}").upload_from_string(
        b"1", if_generation_match=0, timeout=12
    )
    first = time.time()
    state, card = train(index, data, "cuda", limit=350)
    card.update(group=group, worker=worker)
    torch.cuda.synchronize()
    card.update(begin=first, end=time.time())
    out = Path("/tmp") / f"color{index}.npz"
    np.savez_compressed(out, **state)
    card.update(
        **sources,
        gpu=torch.cuda.get_device_name(0),
        torch=str(torch.__version__),
        cuda=torch.version.cuda,
        peakBytes=torch.cuda.max_memory_allocated(),
        sha256=sha(out),
        seconds=time.monotonic() - start,
    )
    report = out.with_suffix(".json")
    report.write_text(json.dumps(card, allow_nan=False))
    for p in (out, report):
        store.blob("resultado/" + p.name).upload_from_filename(
            str(p), if_generation_match=0, timeout=120
        )


if __name__ == "__main__":
    main()
