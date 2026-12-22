"""Panel local reproducible, sin vídeo ni claves externas."""

from metricas281 import ROOT, read
import json, sys


def history():
    path = ROOT / "Centinelas.json"
    if "--generar" in sys.argv:
        prior = ROOT.parent / "Ciclos270"
        a, b, *_ = read(prior / "Caso215.json")
        p = read(prior / "Curvas.json")[302]
        records = []
        for title, k, i, j, full, stop in [
            (
                "Archivo 215 · Detención suave",
                "215",
                a["key"],
                b["key"],
                [100 * u for u in a["programmed"]],
                [100 * u for u in b["programmed"]],
            ),
            (
                "Pareja 303 · Movimiento",
                "Lestres",
                p["a"]["key"],
                p["b"]["key"],
                [u / 100 for u in p["a"]["signal"]],
                [u / 100 for u in p["b"]["signal"]],
            ),
        ]:
            records.append(dict(title=title, k=k, i=i, j=j, full=full, stop=stop))
        path.write_text(json.dumps(records, ensure_ascii=False, indent=1) + "\n")
    results = []
    for r in read(path):
        lookup = {v["key"]: v for v in read(ROOT / "lecturas" / (r["k"] + ".json"))}
        a, b = lookup[r["i"]], lookup[r["j"]]
        assert a["T"] and not b["T"] and b["274"] and not b["244"]
        assert len(r["full"]) == len(r["stop"]) == 38 and max(r["stop"]) < 90
        rows = [
            [v[k]["t90"] if v[k] else None for k in ["244", "256", "274", "280"]]
            for v in [a, b]
        ]
        results.append(
            dict(
                r,
                t=a["T"],
                rows=rows,
                reason=("falso positivo" if b["280"] else b["via"]),
            )
        )
    return results


def make():
    result = read(ROOT / "Resultado.json")
    sets = result["sets"]
    decision = result["decisions"]["280"]
    new = sets["combined"]
    diagnosis = read(ROOT / "Contrastes.json")
    first, second = [diagnosis[k]["first"] for k in ("examen", "confirmación")]
    stops = sorted(
        [
            [k, first.get(k, 0), second.get(k, 0), first.get(k, 0) + second.get(k, 0)]
            for k in sorted(set(first) | set(second))
        ],
        key=lambda a: -a[3],
    )
    assert sum(r[3] for r in stops) == 672 - new["280"]["valid"]

    def interval(k):
        lo, hi = decision["bootstrap"][k]["precision"]["interval"]
        return f"{lo * 100:+.2f} a {hi * 100:+.2f}".replace(".", ",")

    status = (
        "280 cumple los criterios de investigación."
        if decision["passed"]
        else "Se conserva 244 como referencia de investigación."
    )
    status += f" En 672 recuperaciones lentas, los aciertos pasan de {new['244']['hit']} a {new['280']['hit']} y las cifras válidas de {new['244']['valid']} a {new['280']['valid']}. Falsos positivos de 280 en los bancos nuevos · {sets['total']['280']['fp'] + sets['extra']['280']['fp']}. Nuevos frente a 244 en el archivo · {sum(len(d['280']) for k, d in result['new'].items() if k not in ['trial', 'confirm'])}."
    track = "En una prueba separada, la proyección curva produjo 40 cifras válidas y 34 aciertos en 48 recuperaciones. El modelo plano dio 2 cifras y 2 aciertos. Ambos se abstuvieron en los 48 controles."
    motion = "El generador y la reconstrucción comparten supuestos geométricos. El eje, el diámetro y el centro iniciales son conocidos. El examen de MP4 usa otra representación, basada en las normales de la superficie."
    pairs = read(ROOT / "Curvas.json")
    same = sum(p["same"] for p in pairs)
    identical = f"De 640 parejas lentas, {same} presentaron archivos MP4 idénticos en ambos desenlaces. La primera diferencia de píxeles puede aparecer después del cruce."
    uncertainty = f"Variación de precisión respecto de 244 en puntos porcentuales. Intervalo central del 95 % al reponderar manos simuladas 30.000 veces. Examen de {interval('t2')}. Confirmación de {interval('extra')}. Sin validación clínica."
    data = dict(
        sets=sets,
        status=status,
        track=track,
        motion=motion,
        pairs=pairs,
        dates={v["id"]:v for v in read(ROOT/"Desfase.json")["cases"]},
        history=history(),
        stops=stops,
        identical=identical,
        uncertainty=uncertainty,
    )
    panel = (
        (ROOT / "panel.in")
        .read_text()
        .replace(
            "__DATOS__",
            json.dumps(
                data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            ).replace("</", "<\\/"),
        )
    )
    (ROOT / "Panel.html").write_text(panel)
    print("Panel", len(panel))


if __name__ == "__main__":
    make()
