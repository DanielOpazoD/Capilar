import hashlib, json, os, time
from pathlib import Path
import numpy as np
import torch
from red170 import Net, draw, loss, compression


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare(device, root):
    data = {}
    with np.load(root / "banco170.npz", allow_pickle=False) as f:
        for group in ["entrena", "verifica"]:
            a, b = f[group + "_x"], f[group + "_label"]
            assert (
                len(a) == len(b)
                and a.shape[1] == 38
                and np.isfinite(a).all()
                and np.isfinite(b).all()
            )
            data[group] = [
                torch.tensor(x, dtype=torch.float32, device=device) for x in (a, b)
            ]
        for key in ["comprimido", "directo"]:
            a = f[key]
            assert a.shape == (564, 38, 66) and np.isfinite(a).all()
            data[key] = torch.tensor(a, dtype=torch.float32, device=device)
    return data


def train(index, data, device, steps=4500, batch=96, limit=220.0):
    start = time.monotonic()
    torch.manual_seed(1700343 + index % 3)
    x, y = data["entrena"]
    model = Net(index).to(device)
    opt = torch.optim.AdamW(
        model.parameters(), lr=0.001, weight_decay=0.01, fused=device == "cuda"
    )
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=0.0016, total_steps=steps, pct_start=0.11
    )
    history = []
    best = float("inf")
    running = []
    for i in range(1, steps + 1):
        opt.zero_grad(set_to_none=True)
        batch_x, batch_y = draw(x, y, batch)
        if model.family % 2:
            batch_x = compression(batch_x, data["comprimido"], data["directo"], i)
        score = loss(model, batch_x, batch_y)
        if model.family % 2:
            score = score + model.supervise(data["comprimido"], data["directo"], i)
        score.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        running.append(score.detach())
        if (
            i == 1
            or i % 100 == 0
            or i == steps
            or (i % 20 == 0 and time.monotonic() - start > limit)
        ):
            model.eval()
            with torch.inference_mode():
                value = loss(model, *data["verifica"]).item()
            model.train()
            average = torch.stack(running).mean().item()
            running = []
            assert np.isfinite(value + average)
            if value < best:
                selected = i
                best = value
                state = {
                    k: v.detach().cpu().numpy().copy()
                    for k, v in model.state_dict().items()
                }
            history.append(
                dict(
                    step=i,
                    seconds=time.monotonic() - start,
                    loss=average,
                    verification=value,
                )
            )
            if time.monotonic() - start > limit:
                break
    return state, dict(
        index=index,
        channels=x.shape[2],
        family=index // 3,
        parameters=sum(p.numel() for p in model.parameters()),
        history=history,
        steps=i,
        selected=selected,
        batch=batch,
        examples=batch * i,
        train=len(x),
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
            ("program", "entrenar170.py"),
            ("model", "red170.py"),
            ("input", "banco170.npz"),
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
    state, card = train(index, data, "cuda", limit=220)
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
