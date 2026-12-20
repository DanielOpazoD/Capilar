"""Crear el informe sin entrenamiento, decodificación ni conexión de red."""

from verificar143 import ROOT, read


def number(v, n=2):
    return "—" if v is None else f"{v:.{n}f}".replace(".", ",")


def pp(v):
    return number(v * 100)


def interval(pair):
    return " a ".join(map(pp, pair))


def main():
    forecast = read("Pronostico.json")
    twins = read("Intercambio.json")
    factor = read("Factorial.json")
    doc = [
        "# Combinación exponencial y neuronal",
        "La prueba de color incluye tomas rechazadas y requiere blanqueamiento simulado, perfil disponible y destino dentro de 10 s. El error de recuperación está expresado en puntos porcentuales. Cada mano tiene el mismo peso tras promediar primero por video. Se consideran todos los instantes disponibles, sin completar lo que falte después del límite.",
        "La red y la exponencial del 140 parten del mismo déficit estimado. La red 134 es el pronóstico de la ronda anterior. Las dos últimas columnas muestran intervalos descriptivos del 95 % del cambio de error del híbrido, con 2.000 remuestreos por mano. Un intervalo negativo favorece al híbrido. La extrapolación con final libre es un comparador independiente.",
    ]
    for name, label in [
        ("143", "General"),
        ("estres", "Luz y movimiento"),
        ("deriva", "Deriva de color"),
    ]:
        doc += [
            "## " + label,
            "| Grupo | Plazo | Manos | Videos | Híbrido | Red | Exponencial | Final libre | Mantener | Red 134 | Frente a red | Frente a exponencial |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        lines = []
        for group, label in [
            ("all", "Todas las ventanas"),
            ("fixedAll", "5,75 s"),
            ("fixedSlow", "5,75 s en lentos"),
            ("fixedControl", "5,75 s en controles"),
            ("slowBefore", "Lentos previos al cruce"),
            ("slowBeforeIntoTail", "Lentos hacia 90–100 %"),
            ("control", "Todos los controles"),
        ]:
            for h in ("0.5", "1.0", "2.0"):
                r = forecast[name][h][group]
                if not r["hands"]:
                    continue
                v = [
                    label,
                    number(float(h), 1) + " s",
                    str(r["hands"]),
                    str(r["clips"]),
                ]
                v.extend(
                    pp(r["mae"][key])
                    for key in ("hybrid", "neural", "exp", "free", "hold", "prior")
                )
                v.extend(interval(r["versus"][key]) for key in ("neural", "exp"))
                lines.append("| " + " | ".join(v) + " |")
        doc[-1] += "\n" + "\n".join(lines)
        doc += [
            "### Relojes con admisiones idénticas",
            "Se compara el error del T90 sobre las tomas confirmadas por el 142. Esto aísla la estimación temporal. Las tres variantes del 142 cambian sólo la trayectoria proyectada que entra al reloj y conservan los demás rasgos, incluidos los pesos como descriptores, y los mismos coeficientes. Las fechas sugeridas por el 130 se incluyen incluso si su propia regla se habría abstenido.",
            "| Grupo | Estimador | Aciertos / válidas | Error absoluto medio | Sesgo | Errores ≥1 s |\n|---|---|---:|---:|---:|---:|",
        ]
        for g, group in [("all", "Todas"), ("middle", "6 a <8 s")]:
            for key, clock in [
                ("prior", "Propuesta 130"),
                ("measured", "Color observado"),
                ("neural", "Red"),
                ("exponential", "Exponencial"),
                ("hybrid", "Combinación y voto"),
                ("onlyNet", "142 con proyección neuronal"),
                ("onlyExp", "142 con proyección exponencial"),
                ("equal", "142 con promedio simple"),
                ("event", "142 final"),
            ]:
                r = factor[name][g][key]
                doc[-1] += (
                    "\n| "
                    + " | ".join(
                        [
                            group,
                            clock,
                            str(r["hit"]) + " / " + str(r["valid"]),
                            number(r["mae"], 3),
                            number(r["bias"], 3),
                            str(r["large"]),
                        ]
                    )
                    + " |"
                )
        doc += [
            "### Por qué no hubo cifra entre 6 y menos de 8 s",
            "\n".join(
                "- " + str(v) + " · " + k
                for k, v in factor[name]["slowReasons"].items()
            ),
        ]
    a = twins["observed"]["5.75"]
    doc += [
        "## Intercambio de color",
        f"Se usaron {a['pairs']} parejas de {a['hands']} manos con recuperación simulada idéntica hasta el final de la ventana centrada en 5,75 s. Se pregunta en qué video se pronostica mayor recuperación un segundo más tarde. Cada empate cuenta como medio punto. Las intervenciones se aplican a perfiles ópticos. Permutar zonas conserva su color agregado y cambia su posición. La rama estática repite el primer perfil posretirada.",
        "| Centro | Original | IC 95 % | Empates | Congelado | RGB cruzado | Referencias cruzadas | Zonas permutadas | Estático |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for t, a in twins["observed"].items():
        v = [
            t.replace(".", ",") + " s",
            pp(a["win"]),
            interval(a["ci"]),
            str(a["ties"]),
        ]
        v.extend(
            pp(twins[k][t]["win"])
            for k in ["frozen", "swapRGB", "swapReferences", "spatial", "static"]
        )
        doc[-1] += "\n| " + " | ".join(v) + " |"
    doc += [
        "Las cifras de orden se expresan como porcentajes. A los 8,75 s todos los cruces positivos ya ocurrieron. Comparar dos videos no mide la exactitud del T90 en una toma aislada. Los intervalos se calcularon con 10.000 remuestreos de manos."
    ]
    (ROOT / "Pronostico.md").write_text("\n\n".join(doc) + "\n")


if __name__ == "__main__":
    main()
