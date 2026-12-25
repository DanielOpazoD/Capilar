"""Exportar solo arrays numéricos. El lector nunca necesita archivos pickle."""

import numpy as np
from contacto546 import HERE


class Trees:
    def __init__(self, arrays):
        (
            self.root,
            self.left,
            self.right,
            self.key,
            self.threshold,
            self.value,
            self.depth,
        ) = arrays

    def predict(self, x):
        x = np.asarray(x, dtype=np.float32)
        pos = np.broadcast_to(self.root, (len(x), len(self.root)))
        for _ in range(int(self.depth)):
            left = self.left[pos]
            yes = x[np.arange(len(x))[:, None], self.key[pos]] <= self.threshold[pos]
            pos = np.where(left < 0, pos, np.where(yes, left, self.right[pos]))
        assert (self.left[pos] < 0).all()
        vals = self.value[pos].mean(1)
        return vals.ravel() if vals.shape[1] == 1 else vals


def export(model):
    a = [[], [], [], [], [], []]
    start = depth = 0
    for estimator in model.estimators_:
        t = estimator.tree_
        depth = max(depth, t.max_depth)
        a[0].append(start)
        a[1].append(np.where(t.children_left >= 0, t.children_left + start, -1))
        a[2].append(np.where(t.children_right >= 0, t.children_right + start, -1))
        a[3].append(t.feature.clip(0))
        a[4].append(t.threshold)
        a[5].append(t.value[:, :, 0])
        start += t.node_count
    return [np.asarray(a[0]), *[np.concatenate(x) for x in a[1:]], np.array(depth)]


def portable():
    with np.load(HERE / "Mascaras546.npz", allow_pickle=False) as f:
        return tuple(Trees([f[f"{i}_{j}"] for j in range(7)]) for i in range(3))


if __name__ == "__main__":
    from contacto546 import load, data, estimate, GROUPS

    models = load()
    np.savez_compressed(
        HERE / "Mascaras546.npz",
        **{
            f"{i}_{j}": v for i, m in enumerate(models) for j, v in enumerate(export(m))
        },
    )
    portable_models = portable()
    for s in GROUPS["spatial"][::6]:
        x, raw, d, _ = data(s)
        np.testing.assert_allclose(
            estimate(portable_models, x, raw, d),
            estimate(models, x, raw, d),
            rtol=0,
            atol=1e-7,
        )
    print("OK")
