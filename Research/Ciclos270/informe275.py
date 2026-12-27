"""Panel local con datos agregados y la comparación independiente de cada película."""

from metricas275 import ROOT, read
import json

result = read(ROOT / "Resultado.json")
sets = result["sets"]
old = sets["old"]
new = sets["combined"]
assert not result["decisions"]["274"]["passed"]
g = read(ROOT / "tejido/Resultados.json")
pairs = read(ROOT / "Curvas.json")
assert len(pairs) == 640
diagnosis = read(ROOT / "Contrastes.json")
first, second = [diagnosis[k]["first"] for k in ("examen", "confirmación")]
stops = sorted(
    [
        [k, first.get(k, 0), second.get(k, 0), first.get(k, 0) + second.get(k, 0)]
        for k in sorted(set(first) | set(second))
    ],
    key=lambda a: -a[3],
)
assert sum(r[3] for r in stops) == 672 - new["274"]["valid"]


def signed(val):
    return f"{val:+d}" if val else "0"


def group(n):
    return f"{n:,}".replace(",", ".")


def pc(n):
    return f"{n * 100:.1f}".replace(".", ",") + " %"


def interval(k):
    lo, hi = result["decisions"]["274"]["bootstrap"][k]["precision"]["interval"]
    return f"{lo * 100:+.1f} a {hi * 100:+.1f}".replace(".", ",")


status = f"Se conserva Capilar 244. En 672 rellenos lentos simulados, el cambio con 274 fue de {signed(new['274']['valid'] - new['244']['valid'])} cifras y {signed(new['274']['hit'] - new['244']['hit'])} aciertos. Los falsos positivos en el archivo pasaron de {old['244']['fp']} a {old['274']['fp']}. En los bancos nuevos hubo un falso positivo con 274 y ninguno con 244."
track = f"Con giro 3D, combinar dos rastreadores localizó el centro en {group(g['surface']['combinado']['ok'])} de {group(g['surface']['visible'])} cuadros visibles. Tras la oclusión, la superficie curva recuperó las 96 reapariciones en ambos ensayos juntos, con 0 enlaces en 4.368 cuadros de ausencia."
motion = f"En 18 clips dorsales se aceptaron {g['real']['surface']['n']} de 1.080 cuadros. Se desconoce el error anatómico real. Esta prueba es independiente del reloj T90."
same = sum(p["same"] for p in pairs)
identical = f"Entre las 640 parejas lentas, {same} tuvieron archivos MP4 idénticos en ambos desenlaces. Cuando los píxeles coinciden durante toda la película, el vídeo por sí solo no permite separar las respuestas."
uncertainty = f"Variación de precisión entre 244 y 274 en rellenos lentos, en puntos porcentuales. Intervalo central del 95 % al reponderar manos simuladas 30.000 veces. Examen de {interval('t2')}. Confirmación de {interval('extra')}. Este análisis no estima precisión clínica."
data = dict(
    sets=sets,
    status=status,
    track=track,
    motion=motion,
    fp=read(ROOT / "Caso215.json"),
    pairs=pairs,
    stops=stops,
    identical=identical,
    uncertainty=uncertainty,
    codec=read(ROOT / "Codificacion.json"),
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
