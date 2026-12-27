"""Qué casos deja fuera el contraste de geometría y cuánto podrían cambiar sus tasas."""

from parejas150 import target, labels, read_rows, read, write, folder
import numpy as np


def analyze():
    keys = [key for row in read(target / "Codec.json") for key in row["keys"]]
    records = {k: read_rows(k, keys) for k in labels}
    common = np.logical_and.reduce(
        [np.array([r["idx"] is not None for r in rows]) for rows in records.values()]
    )
    positive = np.array([r["T"] is not None for r in records["rgb0"]])
    result = {}
    for label, rows in records.items():
        missing = np.array([r["idx"] is None for r in rows])
        emitted = np.array([bool(r["event"]) for r in rows])

        def group(q):
            used = common & q
            lost = q & ~common
            n = int(q.sum())
            known = int(emitted[used].sum())
            return dict(
                total=n,
                untracked=int(missing[q].sum()),
                outside=int(lost.sum()),
                outsideEmitted=int(emitted[lost].sum()),
                observed=int(emitted[q].sum()),
                commonBounds=[known / n, (known + int(lost.sum())) / n],
            )

        def loss(q):
            value = []
            for i in np.flatnonzero(q):
                with np.load(folder / "fijo" / (keys[i] + ".npz")) as data:
                    if not data.files:
                        continue
                    delta = data[label][:, :, :3].astype(float) - data["rgb0"][
                        :, :, :3
                    ].astype(float)
                    value.append(abs(delta).mean())
            return dict(n=len(value), mae=float(np.mean(value)) if value else None)

        result[label] = dict(
            positive=group(positive),
            negative=group(~positive),
            common=loss(common),
            excluded=loss(~common),
        )
    write(target / "Exclusiones.json", result)


if __name__ == "__main__":
    analyze()
