"""Gráfico vectorial de la prueba factorial. Solo usa estadísticas agregadas."""

import json
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def make():
    data = json.loads((HERE / "Factorial.json").read_text())
    assert len(data["report"]) == 6 and data["usable"] == 16
    lines = [
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 506" role="img" aria-labelledby="title desc">
<title id="title">Cambio de verde al aumentar el contraste del tejido y la exposición</title>
<desc id="desc">A igual exposición, la amplitud del tejido acerca el cambio de verde al único ejemplo humano. Aumentar exposición también eleva la fracción de rojo cercana al máximo.</desc>
<style>text{font-family:system-ui,Arial,sans-serif;fill:#17394a;font-size:15px}.strong{font-weight:650}.small{font-size:13px;fill:#425f70}.number{font-size:16px;font-variant-numeric:tabular-nums}</style>
<rect x="1" y="1" width="918" height="504" rx="18" fill="white" stroke="#d8e4e7"/>
<text x="26" y="40" class="strong" style="font-size:23px">Cambio de verde según tejido y exposición</text>
<text x="26" y="68">16 manos simuladas · 96 videos · mediana y percentiles 10–90 entre manos</text>
<text x="26" y="110" class="strong">Tejido</text><text x="109" y="110" class="strong">Exposición</text>
<text x="229" y="110" class="strong">Cambio de verde de 0,5 a 1,5 s</text>
<text x="700" y="110" class="strong" text-anchor="middle">Mediana</text><text x="835" y="110" class="strong" text-anchor="middle">Rojo ≥250</text>"""
    ]
    for j in range(3):
        lines.append(
            f'<rect x="15" y="{123 + 96 * j}" width="890" height="88" rx="9" fill="#f1f6f7"/>'
        )

    def x(y):
        return 636 + 13.4 * y

    def label(number, n=1):
        return f"{number:.{n}f}".replace(".", ",").replace("-", "−")

    for tick in (-30, -20, -10, 0):
        a = x(tick)
        lines.append(
            f'<path d="M{a} 125 V405" stroke="#d4e0e4"/><text x="{a}" y="428" class="small" text-anchor="middle">{label(tick, 0)}</text>'
        )
    ref = x(data["report"][0]["d18_delta_green"]["example"])
    lines.append(
        f'<path d="M{ref} 125 V405" stroke="#a44331" stroke-width="2" stroke-dasharray="4 4"/>'
    )
    for j, r in enumerate(data["report"]):
        y = 146 + 48 * j
        color = "#006b63" if j % 2 == 0 else "#4e69ab"
        mv = r["d18_delta_green"]
        mx = x(mv["median"])
        lo = x(mv["q10"])
        hi = x(mv["q90"])
        if j % 2 == 0:
            lines.append(
                f'<text x="26" y="{y + 29}" class="strong">×{str(r["tissue"]).removesuffix(".0").replace(".", ",")}</text>'
            )
        lines.extend(
            [
                f'<text x="122" y="{y + 5}" style="fill:{color}" class="number">×{label(r["exposure"])}</text>',
                f'<path d="M{lo} {y} H{hi}" stroke="{color}" stroke-linecap="round" stroke-width="5" stroke-opacity=".52"/>',
                f'<circle cx="{mx}" cy="{y}" r="7.5" fill="{color}" stroke="white" stroke-width="1.5"/>',
                f'<text x="728" y="{y + 5}" text-anchor="end" class="number">{label(mv["median"], 2)}</text>',
                f'<text x="864" y="{y + 5}" text-anchor="end" class="number">{label(100 * r["d18_near_ceiling_r"]["median"])} %</text>',
            ]
        )
    lines.append("""<path d="M26 451 H56" stroke="#a44331" stroke-width="2" stroke-dasharray="4 4"/>
<text x="66" y="456" class="small">Ejemplo humano único · cambio de verde −24,41 niveles y 91,7 % de rojo ≥250.</text>
<text x="26" y="482" class="small">La cercanía al ejemplo describe el color observado. No establece el realismo fisiológico ni valida el T90.</text></svg>""")
    svg = "\n".join(lines) + "\n"
    ET.fromstring(svg)
    (HERE / "Contraste.svg").write_text(svg)


if __name__ == "__main__":
    make()
