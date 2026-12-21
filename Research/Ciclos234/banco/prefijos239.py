"""Localizar cambios de los descriptores hasta la primera diferencia de píxel."""

import numpy as np

from densidad import read_pair
from prefijos import BANK, CLOSE, HERE, get, write

AXES = {
    "perfusion": ((0, 1), (2, 3), (4, 5), (6, 7)),
    "light": ((0, 2), (1, 3), (4, 6), (5, 7)),
    "camera": ((0, 4), (1, 5), (2, 6), (3, 7)),
}


def check(axis, records, interventions, profile):
    pairs = missing = origins = premature = over = 0
    magnitudes = []
    rest_rgb = rest_without_window = no_window = changed_rgb = changed_only_features = 0
    for j, report in enumerate(interventions):
        base = records[j * 8 : j * 8 + 8]
        for i, (left, right) in enumerate(AXES[axis]):
            a, b = base[left], base[right]
            assert a["seed"] == b["seed"] == report["seed"]
            frame = report["firstDifference"][axis][i]
            assert frame >= report["protectedFrames"][axis]
            pairs += 1
            if a["idx"] is None or b["idx"] is None:
                missing += 1
                continue
            if a["onset"] != b["onset"]:
                origins += 1
                continue
            seconds = frame / 30
            times = CLOSE + a["onset"]
            closed = times <= seconds + 1e-8
            # El reposo se reconstruye antes de la retirada. Si no ha cerrado
            # ninguna ventana posterior, la comparación de perfiles es vacía.
            assert seconds > a["onset"]
            u, v = read_pair(a, b)
            rest = np.any(u[0, :127, :3] != v[0, :127, :3])
            rest_rgb += int(rest)
            no_window += int(not closed.any())
            rest_without_window += int(rest and not closed.any())
            changed = np.any(u[1:, :127, :3][closed] != v[1:, :127, :3][closed])
            changed_rgb += int(changed)
            delta = np.abs(profile[a["idx"]] - profile[b["idx"]]).max(axis=1)
            maximum = float(np.max(delta[closed], initial=0.0))
            magnitudes.append(maximum)
            premature += int(maximum > 0)
            changed_only_features += int(maximum > 0 and not changed)
            over += int(np.any((delta > 0) & (times + 1 / 30 < seconds - 1e-8)))
    assert pairs == 384 and len(magnitudes) + missing + origins == pairs
    assert premature <= len(magnitudes) - no_window
    return {
        "pairs": pairs,
        "restDifferentRGB127": rest_rgb,
        "restDifferentRGB127WithoutClosedWindow": rest_without_window,
        "alignedWithClosedWindow": len(magnitudes) - no_window,
        "alignedWithoutClosedWindow": no_window,
        "prematureRGB127": changed_rgb,
        "prematureFeaturesWithUnchangedPostReleaseRGB127": changed_only_features,
        "aligned": len(magnitudes),
        "missing": missing,
        "differentOrigins": origins,
        "differentBeforePixels250": premature,
        "earlierThanOneFrame": over,
        "above001": sum(x > 0.01 for x in magnitudes),
        "maximum": max(magnitudes),
    }


def main():
    assert __debug__
    rows = get(BANK / "registros.json")
    report = get(BANK / "intervencion.json")["details"]
    x = np.load(BANK / "x.npy", mmap_mode="r")[:, :, 178:]
    assert x.shape[1:] == (38, 66)
    results = {axis: check(axis, rows, report, x) for axis in AXES}
    prior = get(HERE / "Prefijos.json")["all"]
    assert prior["aligned"] == results["perfusion"]["aligned"]
    assert (
        prior["features66"]["differentBeforePixels"]
        == results["perfusion"]["differentBeforePixels250"]
    )
    write(HERE / "Adelantos.json", results)
    print("Ventanas verificadas", results)


if __name__ == "__main__":
    main()
