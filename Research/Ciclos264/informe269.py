"""Un panel navegable sin servidor. Todas las decisiones ya están cerradas."""

from metricas269 import ROOT, read
import json

result = read(ROOT / "Resultado.json")
sets = result["sets"]
assert not any(v["passed"] for v in result["decisions"].values())
assert not any(sets[k]["268"]["fp"] for k in ("total", "extra"))
old = sets["old"]
new = sets["combined"]
assert (old["244"]["fp"], old["268"]["fp"]) == (5, 7)
assert (new["244"]["hit"], new["268"]["hit"]) == (141, 145)
g = read(ROOT / "continuidad/Seguimiento.json")
h = read(ROOT / "continuidad/Deformacion.json")["total"]
pairs = read(ROOT / "Curvas.json")
assert len(pairs) == 640 and sum(p["same"] for p in pairs) == 2


def group(n):
    return f"{n:,}".replace(",", ".")


status = "Se mantiene Capilar 244. El candidato 268 ganó cuatro aciertos lentos y no dio falsos positivos en los controles nuevos. En el archivo histórico agregó dos falsos positivos y en la confirmación aumentó el error medio."
track = f"Con deformación, contrastar el inicio y la textura reciente recuperó {group(h['recent']['ok'])} de {group(h['visible'])} cuadros visibles, frente a {group(h['anchors']['ok'])} con el inicio solo. Tras una oclusión no recuperó el punto en ninguna de las {h['recent']['never']} reapariciones."
motion = f"En 18 videos dorsales se aceptaron {g['transfer']['recent']['n']} de 1.080 cuadros. La prueba mide cómo responde el registro ante movimiento añadido. La identidad del tejido y su T90 en esas personas siguen sin referencia."
data = dict(
    sets=sets,
    status=status,
    track=track,
    motion=motion,
    fp=read(ROOT / "Caso215.json"),
    pairs=pairs,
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
dest = ROOT / "Panel.html"
dest.write_text(panel)
print("Panel", len(panel))
