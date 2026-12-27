"""Figura secundaria. Las bandas del lector quedan fuera del examen principal."""

import json


def number(value):
    return f"{value:.2f}".replace(".", ",")


def graph(folder):
    data = json.loads((folder / "Respuesta406.json").read_text())
    values = [row["meanMedian"] for row in data["times"].values()]
    times = [6.5, 7.5, 8.5]
    total = data["total"]
    chart = [
        '<svg viewBox="0 0 380 253" style="width:100%;max-width:510px;height:auto" role="img" aria-label="Tiempo medio estimado por el modelo y T90 simulado" font-size="14" fill="#173747">'
    ]

    def y(t):
        return (8.8 - t) * 77 + 16

    xs = [72, 201, 330]
    for time in times:
        chart.append(
            f'<path d="M45 {y(time)}H368" stroke="#d5e2e3"/><text x="2" y="{y(time) + 4}">{str(time).replace(".", ",")} s</text>'
        )
    for x, time in zip(xs, times, strict=True):
        chart.append(
            f'<text x="{x}" text-anchor="middle" y="224">{str(time).replace(".", ",")} s</text>'
        )
    for v, stroke in [(times, "#6350ad"), (values, "#006f65")]:
        points = " ".join(f"{x},{y(t)}" for x, t in zip(xs, v, strict=True))
        style = 'stroke-dasharray="5 5"' if v is times else ""
        chart.append(
            f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="3" {style}/>'
        )
        for x, t in zip(xs, v, strict=True):
            chart.append(f'<circle cx="{x}" cy="{y(t)}" r="5" fill="{stroke}"/>')
            if v is values:
                chart.append(
                    f'<text text-anchor="middle" x="{x}" y="{y(t) + (-14 if t < 7.8 else 23)}" font-weight="700" fill="{stroke}">{number(t)} s</text>'
                )
    chart.append('<text x="201" y="248" text-anchor="middle">T90 simulado</text></svg>')
    return f"""
    <section id="speed"><div class="pad">
    <div class="kicker">Prueba adicional · 6 manos nuevas · 144 lecturas</div>
    <h2>Si el relleno tarda dos segundos más, ¿cuánto cambia el reloj?</h2>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,365px),1fr));gap:24px;align-items:center;margin-top:18px">
    <div><div class="legend"><strong style="color:#006f65">● Modelo</strong><strong style="color:#6350ad">┄ Referencia</strong></div>
    {"".join(chart)}</div>
    <div><h3>El modelo se desplaza {number(total["continuousMeanChange"])} s en promedio</h3>
    <p class="below">Alargamos la recuperación en cada una de 48 escenas. El modelo ordenó los tres tiempos correctamente en {total["continuousOrdered"]} de 48. La media se acerca al centro del intervalo en ambos extremos.</p>
    <p class="below">El gráfico incluye las abstenciones. Muestra la media de las medianas de la distribución temporal antes de elegir el lado de 8 s. Las cifras que recibe el usuario pasan por filtros adicionales.</p>
    <small class="below">Prueba exploratoria posterior al examen. Cada mano aporta ocho variantes relacionadas. Se conservan la iluminación, la cámara y el movimiento de cada escena.</small></div>
    </div></div></section>"""
