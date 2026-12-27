"""Recalcular el examen sin red, GPU, vídeo o PyTorch. Solo requiere NumPy."""

import csv
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PANELS = ("control", "replica", "lentos", "pausa")
MODES = ("corto", "4", "6", "8")
NAMES = ("544", "550", "556")
EXTRA = ("luzLocal", "derivaReferencia", "rebote", "quietudImpuesta")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read():
    lock = HERE / "Sello556.json"
    record = json.loads((HERE / "Registro556.json").read_text())
    assert record["sello"] == digest(lock)
    for k, h in json.loads(lock.read_text()).items():
        assert digest(HERE / k) == h, k
    groups = {}
    for k in PANELS:
        path = HERE / f"Repetir-{k}.npz"
        assert digest(path) == record["tablas"][k]
        with np.load(path, allow_pickle=False) as f:
            group = {}
            for name in f.files:
                mode, _, key = name.partition("_")
                if mode in MODES:
                    group.setdefault(mode, {})[key] = f[name]
                else:
                    group.setdefault("stress", {})[name] = f[name]
        groups[k] = group
    seeds = np.concatenate([g["corto"]["seed"][::9] for g in groups.values()])
    assert len(seeds) == len(set(seeds)) == 152
    return groups


def combine(groups):
    return {
        k: {name: np.concatenate([d[k][name] for d in groups]) for name in groups[0][k]}
        for k in MODES
    }


def avg(x):
    return round(float(np.mean(x)), 6) if len(x) else None


def q(x, a):
    return float(np.quantile(x, a)) if len(x) else None


def n(z):
    return int(np.count_nonzero(z))


def view(d, name, external=None):
    pred = (
        external
        if external is not None
        else d["pred"]
        if name == "556"
        else d["base"][:, NAMES.index(name)]
    )
    old = np.isfinite(d["base"][:, 0])
    identity = (
        d["core"]
        if name == "544"
        else (
            np.where(old, d["core"], d["anatomy"])
            if name == "550"
            else np.where(d["reason"] == "544", d["core"], d["anatomy"])
            if external is None
            else d["anatomy"]
        )
    )
    value = np.isfinite(pred)
    valid = value & d["visible"]
    error = abs(pred - d["y"])
    success = valid & identity & (error < 0.5)
    unsafe = value & (~d["visible"] | ~identity)
    return pred, value, valid, error, success, unsafe, identity


def measures(d, name, external=None):
    p, value, valid, err, good, unsafe, identity = view(d, name, external)
    visible = d["visible"]
    controls = d["control"]
    wait = ~visible & ~controls
    wrong = value & ~identity
    case = d["case"]
    inrange = valid & identity
    res = dict(
        cifras=n(value),
        visibles=n(visible),
        cifrasVisibles=n(valid),
        aciertos=n(good),
        cobertura=avg(value[visible]),
        util=avg(good[visible]),
        exactitud=avg(good[value]),
        mae=avg(err[valid]),
        sesgo=avg((p - d["y"])[valid]),
        p90=q(err[valid], 0.9),
        maeEnTejido=avg(err[inrange]),
        falloTiempo=n(valid & (err >= 0.5)),
        controles=n(controls),
        fp=n(value & controls),
        detenida=n(value & (case == "detenida")),
        nula=n(value & (case == "nula")),
        porCruzar=n(wait),
        antes=n(wait & value),
        tejido=n(wrong),
        riesgo=n(unsafe),
        manosRiesgo=len(np.unique(d["seed"][unsafe])),
        manosAcierto=len(np.unique(d["seed"][good])),
    )
    if name == "556" and external is None:
        eligible = (d["reason"] != "544") & inrange & np.isfinite(d["radius"])
        res.update(
            radio90Mediano=q(d["radius"][eligible], 0.5),
            dentroRadio=avg((err <= d["radius"])[eligible]),
            nRadio=n(eligible),
        )
    return res


def bootstrap(d, change):
    # Muestreo emparejado por mano. Las tres codificaciones se remuestrean en bloque.
    num = change.reshape(-1, 9).sum(1)
    den = d["visible"].reshape(-1, 9).sum(1)
    ix = np.random.default_rng(556).integers(0, len(den), size=(10000, len(den)))
    base = den[ix].sum(1)
    draw = num[ix].sum(1)[base > 0] / base[base > 0]
    return [q(draw, a) for a in [0.025, 0.975]]


def details(d, short):
    out = {name: measures(d, name) for name in (NAMES if short else ["556"])}
    val = out["556"]
    p, value, valid, err, good, bad, identity = view(d, "556")
    if short:
        old, issued, _, _, before, failed, _ = view(d, "544")
        assert np.all(p[issued] == old[issued])
        extra = value & ~issued
        change = good.astype(int) - before
        val.update(
            nuevos=n(extra),
            nuevosAciertos=int(change.sum()),
            manosNuevas=len(np.unique(d["seed"][extra])),
            riesgosNuevos=n(bad & ~failed),
            fpNuevos=n(extra & d["control"]),
            anticipacionesNuevas=n(extra & ~d["visible"] & ~d["control"]),
            tejidoNuevo=n(extra & ~identity),
            ic95Cambio=bootstrap(d, change),
        )
    v = d["visible"]
    pos = d["case"] == "llega"
    c = d["control"]
    ok = v & d["anatomy"]
    m = d["zoneMask"] & pos[:, None]
    out["pronostico"] = dict(
        zonas=n(m),
        inmovil=avg(d["zoneHold"][m]),
        final=avg(d["zonePred"][m]),
        cambio=avg(abs(d["forecast"] - d["delta"])[pos]),
        sinCambio=avg(abs(d["delta"])[pos]),
        fraccion=avg(abs(d["progress"] - d["actual"])[pos]),
        errorT90Forzado={
            key: avg(abs(z - d["y"])[ok])
            for key, z in dict(
                constante=d["fixed"],
                soloTiempo=d["timeOnly"],
                directo=d["rawClock"][:, 0],
                futuro=d["rawClock"][:, 1],
                progresion=d["rawClock"][:, 2],
                pares=d["rawClock"][:, 3],
                consenso=d["net"],
                curva=d["posterior"],
                combinado=d["raw"],
            ).items()
        },
        nT90=n(ok),
        activosSinSoporte=n(v & ~d["ok"]),
        elegibles=n(d["eligible"] & v),
        mesetas=n(d["equivalent"] & v),
        mesetasEnControles=n(d["equivalent"] & c),
        confianzaMeseta=n(value & d["equivalent"]),
        estableEnControles=n((d["steady"] > 0.8) & c),
        estableEnVisibles=n((d["steady"] > 0.8) & v),
    )
    for kind, mask in dict(
        guante=d["glove"],
        sinGuante=~d["glove"],
        vecino=d["neighbor"],
        movimiento=d["motion"] > 0,
        rgb=d["crf"] == 0,
        crf18=d["crf"] == 18,
        crf28=d["crf"] == 28,
        contrasteBajo=d["gain"] <= 1.3,
        rapido=d["y"] <= 2,
        medio=(d["y"] > 2) & (d["y"] < 6),
        lento=d["y"] >= 6,
        cerca=d["y"] >= 7.5,
    ).items():
        out.setdefault("grupos", {})[kind] = [
            n(good & mask),
            n(v & mask),
            n(value & mask & c),
            n(mask & c),
            avg(err[valid & mask]),
        ]
    out["motivos"] = {
        k: [
            n(d["reason"] == k),
            n((d["reason"] == k) & v),
            n((d["reason"] == k) & good),
        ]
        for k in (
            "544",
            "soporte",
            "persistencia",
            "confianza",
            "meseta",
            "curvatura",
            "temporal",
        )
    }
    return out


def pair(d):
    s = d["stress"]
    return dict(
        pares=len(s["gemelos"]),
        minimo=float(s["gemelos"].min()),
        maximo=float(s["gemelos"].max()),
        mediana=q(s["gemelos"], 0.5),
        hasta12=n(s["gemelos"] >= 1.2),
        igualPorCodec=[n(k) for k in s["prefijoIgual"].reshape(-1, 3).T],
        iguales=n(s["prefijoIgual"]),
        prefijos=len(s["prefijoIgual"]),
        fugaMaxima=float(max(s["diferenciaPorFuturo"])),
    )


def stress(g):
    out = {}
    for mode in ("4", "8"):
        d = {k: v[1::3] for k, v in g[mode].items()}
        base = measures(d, "556")
        out[mode] = {"intacto": base}
        for k in EXTRA:
            p = g["stress"][f"{k}_{mode}"]
            r = measures(d, "556", p)
            r["fpNuevos"] = n(d["control"] & np.isfinite(p) & ~np.isfinite(d["pred"]))
            out[mode][k] = r
    return out


def drift(g):
    out = {}
    for mode in ("4", "6"):
        a, b = g[mode]["pred"], g["8"]["pred"]
        i = np.isfinite(a) & np.isfinite(b)
        out[mode] = dict(
            comunes=n(i),
            retiradas=n(np.isfinite(a) & ~np.isfinite(b)),
            cambio=avg(abs(a - b)[i]),
            cambioGrande=n(abs(a - b) >= 0.5),
        )
    return out


def verdict(tables):
    goals = {}
    for k in PANELS:
        a = tables[k]["corto"]
        old, new = a["544"], a["556"]
        goals[k] = {"seguro": new["riesgosNuevos"] == 0}
        if k in PANELS[:2]:
            goals[k].update(
                mejora=new["aciertos"] > old["aciertos"],
                mae=all(p["mae"] is not None for p in [old, new])
                and new["mae"] <= old["mae"] + 0.02,
            )
    return dict(pruebas=goals, supera=all(all(x.values()) for x in goals.values()))


def write_rows(groups):
    with (HERE / "Tomas556.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "panel",
                "ventana",
                "toma",
                "mano",
                "caso",
                "crf",
                "guante",
                "vecino",
                "corteReal",
                "observado",
                "T90Referencia",
                "visible",
                "nivelReal",
                "limite",
                "centroValido",
                "huellaValida",
                "T544",
                "T550",
                "T556",
                "origen",
                "acierto",
                "falloSeguridad",
                "errorAbsoluto",
                "puntaje",
                "nivelEstimado",
                "mesetaEstricta",
                "radioExploratorio",
            ]
        )

        def num(v):
            return round(float(v), 6) if np.isfinite(v) else ""

        for k, g in groups.items():
            for mode in MODES:
                d = g[mode]
                p, value, valid, error, good, unsafe, _ = view(d, "556")
                for i, t in enumerate(p):
                    short = mode == "corto"
                    writer.writerow(
                        [
                            k,
                            mode,
                            d["id"][i],
                            d["seed"][i],
                            d["case"][i],
                            d["crf"][i],
                            d["glove"][i],
                            d["neighbor"][i],
                            num(d["cut"][i]),
                            num(d["end"][i]),
                            num(d["y"][i]) if not d["control"][i] else "",
                            d["visible"][i],
                            num(d["actual"][i]),
                            num(d["Tlimit"][i]) if d["case"][i] == "detenida" else "",
                            d["core"][i],
                            d["anatomy"][i],
                            *[num(m) if short else "" for m in d["base"][i]],
                            num(t),
                            d["reason"][i],
                            good[i],
                            unsafe[i],
                            num(error[i]) if valid[i] else "",
                            num(d["score"][i]),
                            num(d["progress"][i]),
                            d["equivalent"][i],
                            num(d["radius"][i])
                            if value[i] and d["reason"][i] != "544"
                            else "",
                        ]
                    )


def run():
    groups = read()
    allgroups = dict(
        **groups,
        ordinarios=combine([groups[k] for k in PANELS[:2]]),
        todos=combine(list(groups.values())),
    )
    tables = {
        k: {mode: details(g[mode], mode == "corto") for mode in MODES}
        for k, g in allgroups.items()
    }
    out = dict(
        tablas=tables,
        criterios=verdict(tables),
        pares=pair(groups["pausa"]),
        estres={k: stress(g) for k, g in groups.items()},
        cambios={k: drift(g) for k, g in allgroups.items()},
    )
    (HERE / "Resultados556.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    write_rows(groups)
    for k in allgroups:
        for mode, x in tables[k].items():
            a = x["556"]
            print(
                k,
                mode,
                *(
                    a[m]
                    for m in ("aciertos", "visibles", "mae", "fp", "antes", "tejido")
                ),
            )
    print(out["criterios"])
    return out


if __name__ == "__main__":
    run()
