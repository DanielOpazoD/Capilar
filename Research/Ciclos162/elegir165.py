import numpy as np, sys
from bancos162 import ROOT, CACHE, stack164, write, PAST
from evidencia165 import decision, train
from reloj165 import train as timing
from desarrollo139 import summary


def main(dry):
    d = dict(np.load(CACHE / "history.npz"))
    if dry:
        from bancos156 import stack157

        r = stack157()
        r.update(half=r["vote"], one=r["stable"])
    else:
        r = stack164()
    gate, report = train(d, r)
    selected, _ = decision(d, r, gate)
    assert not np.any(selected & ~d["ok"])
    policy, clocks = timing(d, r, selected)
    k = "/".join(gate[j] for j in ["eligible", "name", "veto"])
    out = dict(
        gate=k,
        clock=policy["name"],
        baseline=summary(d, d["past"]),
        chosen=report[k],
        tests=report,
        clocks=clocks,
    )
    print(k, report[k]["held"]["all"], report[k]["pooled"]["all"])
    for j in ("frozen", policy["name"]):
        print(j, clocks[j]["all"], clocks[j]["slow"])
    if not dry:
        write(ROOT / "r165/Desarrollo.json", out)
        write(
            ROOT / "r165/Politica.json",
            dict(
                gate=gate,
                clock=policy,
                profiles=len(selected),
                hands=len(np.unique(d["hand"])),
                banks=PAST,
            ),
        )


if __name__ == "__main__":
    main("--ensayo" in sys.argv)
