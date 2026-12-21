"""Examen tras fijar la política. Las imágenes se leen sin sus etiquetas."""

import csv, sys
import numpy as np, torch
import bancos168 as b
import campo168
from bancos168 import (
    ROOT,
    NEW,
    folder,
    names,
    read,
    write,
    legacy,
    summarize,
    films,
    policy142,
    policy148,
)
from verificar173 import OUT, measure, dictamen, methods, suffix
from lector166 import last_policy, date
from lector172 import initial, finalize, diagnostic, explain, verify
from inferir170 import infer as infer170
from lector148 import screen
from lector142 import finish as finish142
from reloj147 import finish as finish148
from reloj153 import finish
from confirmar153 import uncertain, decide
from inferir134 import infer as infer134, load as nets134
from inferir140 import infer as infer140
from inferir146 import infer as infer146
from inferir152 import infer
from inferir157 import infer as infer157
from confirmar159 import inputs, decide as gate
from reloj159 import motion, finish as finish160


from explorar168 import find
from inferir164 import infer as infer164
from evidencia165 import decision, signals


def evaluate(k, codec=False):
    verify()
    name = names[k]
    tag = suffix[name] if not codec else name
    target = OUT if not codec else ROOT / "r168"
    if (target / ("Lecturas" + tag + ".json")).exists():
        raise FileExistsError("Examen ya abierto")
    policy = b.policy154()
    new = last_policy()
    policy166 = read(ROOT.parent / "Ciclos162/r165/Politica.json")
    policy172 = read(ROOT / "r171/Politica.json")
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    rows, x, *_ = campo168.profiles(name)
    x = x.copy()
    x[:, :, :172] = 0
    base, m, f, o = screen(x, policy148())
    n = infer(x, False, False)
    risk, conflict = uncertain(x, f["persistent"])
    rr, a, sat = films(k)
    assert [r["key"] for r in rr] == [r["key"] for r in rows]
    np.testing.assert_array_equal(x[:, :, 172:], a.x[:, :, 172:])
    v = infer134(nets134(), a.x)
    old, prior, last = summarize(legacy(a, sat), v, a.x)
    sel, margin = decide(n, m, f, risk, old["previous"], policy["gate"], conflict)
    rescue = base | (
        f["persistent"] & old["previous"] & (risk + 0.012 * np.maximum(-m, 0) < 0.031)
    )
    assert np.all((~base) | sel | (conflict & ~old["previous"]))
    frozen = sel.copy()
    q = infer157(x, False, False)
    design = inputs(n, q, f, m, risk, old["previous"])
    sel, margin = gate(frozen, margin, design, new["gate"])
    assert np.all(sel[frozen])
    past = sel.copy()
    obs = signals(past, old["previous"], f, m, design, q, motion(x))
    r164 = infer164(x)
    brain, w = decision(obs, r164, policy166["gate"])
    geom = [find(name, r["key"]) for r in rr if r["idx"] is not None]
    assert len(geom) == len(past) and all(g is not None for g in geom)
    sel = brain & np.array([g["accepted"] for g in geom])
    former = sel.copy()
    r170 = infer170(x)
    first, u, d = initial(old, f, m, x, q, design, frozen, r164, r170, policy172, codec)
    masked = [
        dict(
            key=r["key"],
            confirmed=bool(first[r["idx"]]) if r["idx"] is not None else False,
        )
        for r in rr
    ]
    write(target / f"Inicio{tag}.json", masked)
    # Sólo entonces calcular las proyecciones y la fecha de 160.
    h = infer140(x, True, False)
    z = infer146(x, True, False)
    proj = infer(x, True, False)
    for key in n:
        np.testing.assert_array_equal(n[key], proj[key])
    np.savez(dest / "152.npz", **proj)
    np.savez(
        dest / "detector.npz",
        previous=old["previous"],
        base=base,
        margin=m,
        risk=risk,
        conflict=conflict,
        persistent=f["persistent"],
        sel=sel,
        brain=brain,
        past=past,
        frozen=frozen,
    )
    reference, _ = finish142(f["earlier"], a.start, old, h, policy142())
    combined, _ = finish148(rescue, a.start, old, h, z, o, policy148()["clock"])
    previous, _ = finish(frozen, a.start, old, h, z, o, proj, policy["clock"])
    prior160, _ = finish160(
        past, a.start, old, h, z, o, proj, q, motion(x), policy["clock"], new["clock"]
    )
    prior166, _ = date(former, a.start, old, h, z, o, proj, obs, r164, policy166)
    events, clocks = finalize(
        a.start, old, h, z, o, proj, first, u, d, geom, r170, policy172, codec
    )
    other, ou, od = initial(
        old, f, m, x, q, design, frozen, r164, r170, policy172, not codec
    )
    swapped, _ = finalize(
        a.start, old, h, z, o, proj, other, ou, od, geom, r170, policy172, not codec
    )
    masked = [
        dict(
            key=r["key"],
            confirmed=bool(events[r["idx"]]) if r["idx"] is not None else False,
        )
        for r in rr
    ]
    write(target / f"Confirmacion{tag}.json", masked)
    np.savez(dest / "170.npz", **r170)
    if name == "estres":
        np.savez(dest / "old.npz", **old)
        np.save(dest / "start.npy", a.start)
    np.savez(dest / "164.npz", **r164)
    np.savez(dest / "157.npz", **q)
    if codec:
        slots = {d["seed"]: d["slot"] for d in read(ROOT / "r168/Codec.json")}
    with (target / f"Lecturas{tag}.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "mano",
                "toma",
                "variante",
                "guante",
                "camara",
                "T90_simulado",
                "82B",
                "85",
                "130",
                "136",
                "142",
                "148",
                "148-R",
                "154",
                "160",
                "166",
                "172",
                "anuncio_relativo",
                "motivo",
                "margen",
            ]
        )
        for r, verdict in zip(rr, masked, strict=True):
            i = r["idx"]
            if codec:
                r["slot"] += slots[r["seed"]]
            r.update(
                base=r["anchor"],
                prev=prior[i] if i is not None else r["origin"],
                last=last[i] if i is not None else r["origin"],
                reference=reference[i] if i is not None else None,
                prior148=combined[i] if i is not None and base[i] else None,
                rescue=combined[i] if i is not None else None,
                prior154=previous[i] if i is not None else None,
                prior160=prior160[i] if i is not None else None,
                prior166=prior166[i] if i is not None else None,
                swapped=swapped[i] if i is not None else None,
                event=events[i] if i is not None else None,
            )
            assert (
                r["key"] == verdict["key"] and bool(r["event"]) == verdict["confirmed"]
            )
            r["diagnostic"] = (
                diagnostic(i, d, u, first, geom, clocks) if i is not None else {}
            )
            r["reason"] = explain(r["diagnostic"])
            writer.writerow(
                [
                    r["seed"],
                    r["key"],
                    r["slot"],
                    r["glove"],
                    r["camera"],
                    r["T"],
                    *[r[j]["t90"] if r[j] else None for j in methods],
                    r["event"]["at"] - r["start"] if r["event"] else None,
                    r["reason"],
                    r["diagnostic"].get("margin"),
                ]
            )
    write(target / f"Lecturas{tag}.json", rr)
    result = measure(rr, name)
    write(target / f"Medidas{tag}.json", result)
    print(
        k, result["all"]["event"], result["middle"]["event"], result["new"], flush=True
    )


if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in sys.argv[1:]:
        if k == "final":
            write(OUT / "Dictamen.json", dictamen())
            print(dictamen())
        elif k == "rgb0":
            assert len(sys.argv) == 2
            b.CACHE = campo168.CACHE = b.CACHE / "codec"
            names[k] = k
            NEW.append(k)
            evaluate(k, True)
        else:
            assert k in NEW
            evaluate(k)
