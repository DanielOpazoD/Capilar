"""Distinguir error de retirada, error terminal y abstención. Sólo diagnóstico."""

from verificar161 import OUT, read, suffix, score, stats, methods
from contraste161 import bootstrap
from collections import Counter
import json


def inspect():
    rows = [r for tag in suffix.values() for r in read(f"Lecturas{tag}.json")]
    positive = [r for r in rows if r["T"] is not None]
    events = [r for r in positive if score(r, r["event"])["valid"]]
    missed = Counter(r["reason"] for r in positive if not r["event"])
    errors = []
    for r in events:
        error = r["event"]["t90"] - r["T"]
        start = r["event"]["onset"] - r["start"]
        if abs(error) >= 1:
            errors.append(
                dict(
                    key=r["key"],
                    seed=r["seed"],
                    slot=r["slot"],
                    T=r["T"],
                    predicted=r["event"]["t90"],
                    deltaStart=start,
                    deltaDuration=error,
                    deltaEndpoint=error + start,
                    alternatives=r["diagnostic"]["clocks"],
                )
            )
    return dict(
        total={k: stats(rows, k) for k in methods},
        interval=bootstrap(positive),
        missing=missed,
        errors=errors,
        delayedAnnouncement=sum(score(r, r["event"])["over10"] for r in events),
        byCamera={
            k: stats([r for r in rows if r["camera"] == k], "event")
            for k in sorted(set(r["camera"] for r in rows))
        },
        byGlove={
            str(k): stats([r for r in rows if r["glove"] == k], "event")
            for k in (False, True)
        },
    )


if __name__ == "__main__":
    report = inspect()
    print(report["missing"], report["delayedAnnouncement"])
    print(report["interval"]["prior148"], report["interval"]["prior154"])
    (OUT / "Errores.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )
