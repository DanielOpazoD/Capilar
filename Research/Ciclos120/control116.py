"""Comparador histórico con la misma intervención en densidad de color."""

from perturbacion122 import *
from redlocal import load as old
from motor108 import predict
from evidencia108 import sigmoid


def run(x):
    o = predict(old(), x)
    scores = sigmoid(o[0]).mean(1)
    vote = 0.70 * scores[:, -1] + 0.30 * scores[:, -3:].mean(1)
    return dict(vote=vote, date=o[3][:, :, -1].mean(1), rgb=o[2].mean(1), curve=scores)


def compare(name):
    torch.set_num_threads(1)
    dest = folder("119")
    t = np.array(
        [r["T"] or -1 for r in read(dest / "rows.json") if r["idx"] is not None]
    )
    x = np.load(dest / "x.npy")
    p = run(x)
    u = run(alter(x, name))
    delta = abs(p["date"] - u["date"])
    vote = p["vote"]
    other = u["vote"]
    pos = t > 0
    slow = t >= 6
    prefix = max(
        float(abs(u[k][:, AXIS <= 5] - p[k][:, AXIS <= 5]).max())
        for k in ["curve", "rgb"]
    )
    assert prefix < 1e-4
    return name, dict(
        profiles=len(x),
        positive=int(pos.sum()),
        slow=int(slow.sum()),
        prefix=prefix,
        meanDateShift=float(delta[pos].mean()),
        slowDateShift=float(delta[slow].mean()),
        overHalf=int((delta[pos] >= 0.5).sum()),
        overHalfSlow=int((delta[slow] >= 0.5).sum()),
        newVotes=int(((other >= 0.5) & (vote < 0.5) & ~pos).sum()),
        lostVotes=int(((other < 0.5) & (vote >= 0.5) & pos).sum()),
        meanVoteShift=float(abs(other - vote).mean()),
    )


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        report = dict(pool.map(compare, ["common", "opposite", "center"]))
    write(ROOT / "r122/Control116.json", report)
    print(report)
