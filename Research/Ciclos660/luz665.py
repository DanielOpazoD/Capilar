"""Comparar 609, 654 y la media adaptativa sobre la familia ilustrativa de 659.

El visor no utiliza información de los exámenes 664 o 665. Generar desde
Research/Ciclos660 con entorno.sh cargado y "$P" -B luz665.py.
"""

import argparse
import json
from pathlib import Path

import luz659 as previous
import numpy as np

import banco660 as bank
import color660
from entrenar660 import networks

DEST = bank.WORK / "Luz665.html"


def payload(device="cpu"):
    meta, args, target = previous.select()
    old, new = networks(args, device)
    hybrid, weight, _ = color660.combine(old, new, *args)
    meta["weight"] = weight.round(8).tolist()
    for key, field in (
        ("camera", args[0][:, 20:, :13]),
        ("truth", target),
        ("old", old),
        ("regional", new),
        ("hybrid", hybrid),
    ):
        x = np.asarray(field, float)
        if x.shape != (3, 101, 13, 3) or not np.isfinite(x).all():
            raise ValueError("Mapa incompatible")
        x = np.concatenate([x, x.mean(2, keepdims=True)], axis=2)
        meta[key] = (100 * np.expm1(x / 22)).round(5).tolist()
    return meta


STYLE = r"""
.blend{margin:12px 0 0;display:grid;grid-template-columns:1fr 1.2fr;gap:22px;align-items:center}
.blend h3{font-size:14px}
.blend p{font-size:12px;line-height:1.35;margin-top:3px}
.parts{display:flex;justify-content:space-between;gap:5px;font-weight:630;font-size:13px}
.parts span:first-child{color:#375c7c}.parts span:last-child{color:var(--sea)}
#mix{display:flex;height:10px;width:100%;gap:2px;border-radius:5px;overflow:hidden;margin:5px 0}
#mix i:first-child{background:#587793}#mix i:last-child{background:#0a8d7e}
#mix i{display:block;flex-shrink:1;min-width:0}
#methods{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:9px}
#methods button{display:flex;flex-direction:column;gap:5px;align-items:stretch;text-align:left;padding:9px 12px;font-size:13px;font-weight:600;color:var(--ink);border-color:#bad1d5}
#methods button[aria-pressed=true]{background:#edf7f5;border-color:var(--sea);box-shadow:inset 0 0 0 1px var(--sea);color:var(--sea)}
#methods button[aria-pressed=true] output{color:var(--sea)}
#methods output{font-size:17px;font-weight:680;line-height:1.2}
#methods button:hover{border-color:var(--sea)}
#methods button span{display:flex;gap:5px;align-items:center}
#methods button span:before{content:"";width:9px;height:9px;border-radius:50%;border:1px solid #92a9b2;display:block}
#methods button[aria-pressed=true] span:before{background:var(--sea);box-shadow:inset 0 0 0 2px white;border-color:var(--sea)}
#errLabel{font-size:13px;font-weight:550;line-height:1.3;margin-top:12px}
#errHelp{font-size:12px;margin-top:5px}
@media(max-width:720px){
 .blend{grid-template-columns:1fr;gap:7px}.blend h3{justify-content:start}
 #methods{gap:5px}#methods button{padding:8px 6px;gap:5px;font-size:12px}
 #methods output{font-size:14px}#errLabel{font-size:12px}
}
@media(max-width:410px){
 #methods button{font-size:11px;letter-spacing:-.1px;padding:8px 3px;align-items:center}
 #methods output{font-size:13px}#methods button span{gap:4px}
 .blend h3{flex-direction:row;justify-content:start;font-size:13px}.blend p{font-size:12px}
}
"""
BLEND = r"""
 <div class="blend">
  <div><h3>Cómo combina el color la fusión 660</h3>
   <p>El peso se estima con toda la toma y se mantiene fijo. Las diferencias entre las zonas proceden de 609.</p>
  </div>
  <div>
   <div class="parts"><span id="p609"></span><span id="p654"></span></div>
   <div id="mix" aria-hidden="true"><i id="leftPart"></i><i id="rightPart"></i></div>
  </div>
 </div>
"""
TABLE = r"""
 <p id="errLabel"></p>
 <div id="methods" role="group" aria-label="Elegir el método que se muestra en el mapa central y la curva verde">
  <button data-model="old" aria-pressed="false"><span>609</span><output id="errold"></output></button>
  <button data-model="regional" aria-pressed="false"><span>654</span><output id="errregional"></output></button>
  <button data-model="hybrid" aria-pressed="true"><span>Fusión 660</span><output id="errhybrid"></output></button>
 </div>
 <p id="errHelp">Elige un método para ver su mapa y su curva. Un error menor indica un color más cercano al tejido simulado.</p>
"""
COMPARE = r"""
 const mix=data.weight[scene];
 txt("p609","609 · "+f(100*(1-mix),1)+" %");
 txt("p654","654 · "+f(100*mix,1)+" %");
 el("leftPart").style.width=100*(1-mix)+"%";
 el("rightPart").style.width=100*mix+"%";
 const name=el("method").selectedOptions[0].textContent;
 txt("currentMethod",name);names[1]=name;
 const val=el("method").value;
 txt("errLabel","Error absoluto medio de "+parts[channel].toLowerCase()+" durante los 10 s · "+(zone===13?"Media de las 13 zonas":"Zona "+(zone+1)));
 for(const btn of document.querySelectorAll("[data-model]")){
   const key=btn.dataset.model;
   btn.setAttribute("aria-pressed",String(key===val));
   const error=data[key][scene].reduce((s,row,i)=>s+Math.abs(row[zone][channel]-data.truth[scene][i][zone][channel]),0)/101;
   txt("err"+key,f(error,3)+" pp");
 }
"""


def template():
    page = previous.PAGE
    model = '<option value="hybrid">Fusión 660</option><option value="old">609</option><option value="regional">654</option>'
    changes = (
        ("Capilar 659", "Capilar 665"),
        (
            "El color del pulpejo bajo otra luz",
            "¿Qué cambio de color corresponde al tejido?",
        ),
        (
            "Una misma familia, 13 zonas y tres escenas. Compara lo que registra la cámara con el cambio del tejido bajo luz fija.",
            "Compara tres métodos de reconstrucción bajo luz fija. Sigue las mismas 13 zonas durante una recuperación, una recuperación parcial y una sombra.",
        ),
        (
            '<option value="regional">Regional</option><option value="control">De control</option>',
            model,
        ),
        ("</style>", STYLE + "</style>"),
        (' <div class="maps">', BLEND + ' <div class="maps">'),
        (
            '<span class="dash"></span>Estimación</h3>',
            '<span class="dash"></span><span id="currentMethod">Fusión 660</span></h3>',
        ),
        (" <details>", TABLE + " <details>"),
        (
            "Ambas estimaciones promedian dos redes. El control aprende el color medio. El modelo regional añade objetivos para la variación entre zonas, la consistencia ante cambios ópticos y la dirección del cambio en el tejido.",
            "609 estima diferencias locales y 654 aprende la variación regional bajo cambios de luz. La fusión 660 conserva las diferencias de cada zona respecto de la media de 609 y ajusta esa media hacia la estimación de 654. Los porcentajes de mezcla se aplican en el espacio logarítmico antes de convertir el resultado a cambio relativo. Los errores de este ejemplo corresponden al canal y la zona elegidos.",
        ),
        (
            "[data.camera,data.truth,data.control,data.regional]",
            "[data.camera,data.truth,data.old,data.regional,data.hybrid]",
        ),
        (" legend();plot();", COMPARE + " legend();plot();"),
        (
            "init();update();",
            """for(const button of document.querySelectorAll("[data-model]")){
  button.onclick=()=>{el("method").value=button.dataset.model;update()};
}
init();update();""",
        ),
    )
    for src, dst in changes:
        expected = 2 if src == "Capilar 659" else 1
        if page.count(src) != expected:
            raise ValueError("Cambió la plantilla de luz")
        page = page.replace(src, dst)
    return page


def render(data, dest=DEST):
    path = Path(dest)
    if path.suffix.lower() != ".html" or path.is_symlink():
        raise ValueError("Se necesita una salida HTML")
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, separators=(",", ":"), allow_nan=False)
    path.write_text(
        template().replace("/*DATOS*/", raw.replace("<", r"\u003c")), encoding="utf-8"
    )
    return path


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--salida", type=Path, default=DEST)
    cli.add_argument("--device", default="cpu")
    args = cli.parse_args()
    print(render(payload(args.device), args.salida))
