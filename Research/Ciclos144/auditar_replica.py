"""Comprobar decisiones de la réplica 148-R y compararlas por mano."""

from pathlib import Path
import json, hashlib
from verificar149 import methods, stats, suffix, read, score
from contraste149 import bootstrap

HERE = Path(__file__).resolve().parent
DEST = HERE / "r148r"


def run():
    for path, sha in json.loads((DEST / "Sello.json").read_text()).items():
        assert hashlib.sha256((HERE / path).read_bytes()).hexdigest() == sha
    rr = json.loads((DEST / "Lecturas.json").read_text())
    assert len(rr) == 768 and len({r["key"] for r in rr}) == 768
    hands = {r["seed"] for r in rr}
    assert len(hands) == 96 and len({(r["seed"], r["slot"]) for r in rr}) == 768
    assert not hands & {
        r["seed"] for tag in suffix.values() for r in read("Lecturas" + tag + ".json")
    }
    for r in rr:
        assert r["slot"] in range(8)
        assert 6 <= r["T"] < 8 if r["slot"] % 2 == 0 else r["T"] is None
        added = r["persistent"] and r["last"] and r["risk"] < 0.031
        assert bool(r["extra"]) == bool(r["event"] or added)
        if r["event"]:
            assert r["event"] == r["extra"]
        if r["extra"]:
            assert abs(r["extra"]["at"] - r["onset"] - 9.9) < 1e-6
            assert not score(r, r["extra"])["future"]
    table = {k: stats(rr, k) for k in (*methods, "extra")}
    a, b = table["event"], table["extra"]
    new = {k: sorted(set(b["fpKeys"]) - set(table[k]["fpKeys"])) for k in methods}
    criteria = dict(
        gain=b["valid"] > a["valid"],
        hits=b["hit"] > a["hit"],
        accuracy=b["hit"] * a["valid"] >= a["hit"] * b["valid"],
        mae=b["mae"] <= a["mae"],
        safety=not any(new.values()),
    )
    gained = [r for r in rr if r["extra"] and not r["event"]]
    comparison = bootstrap(
        [dict(r, reference=r["event"], event=r["extra"]) for r in rr if r["T"]]
    )
    report = dict(
        criteria=criteria,
        success=all(criteria.values()),
        new=new,
        metrics=table,
        additional=stats(gained, "extra"),
        additionalHands=len({r["seed"] for r in gained}),
        interval={
            ("event" if k == "reference" else k): v for k, v in comparison.items()
        },
        condition={
            tag: {
                k: stats([r for r in rr if r["slot"] // 2 == i], k)
                for k in ("base", "last", "reference", "event", "extra")
            }
            for i, tag in enumerate(["clean", "light", "move", "both"])
        },
    )
    (DEST / "Resultado.json").write_text(
        json.dumps(report, allow_nan=False, indent=1) + "\n"
    )
    print(criteria, report["additional"], report["additionalHands"])
    print(report["interval"]["event"])


if __name__ == "__main__":
    run()
