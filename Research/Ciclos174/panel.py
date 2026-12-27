from datos174 import ROOT, read
import json

data = dict(
    cases=read(ROOT / "Ejemplos.json"),
    results=read(ROOT / "Resultado.json"),
    scores=read(ROOT / "Contrastes.json")["scores"],
)
(ROOT / "Panel.html").write_text(
    (ROOT / "Panel.in.html")
    .read_text()
    .replace("DATOS_AQUI", json.dumps(data, ensure_ascii=False, allow_nan=False))
)
