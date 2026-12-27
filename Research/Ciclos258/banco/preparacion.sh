#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
# Ciclos168 tiene dos reconstruir168.py. Solo el del reto expone plan y scene.
(
    export PYTHONPATH="$D/reto:$PYTHONPATH"
    "$P" -B - <<'END'
import os
from importlib.util import find_spec
from pathlib import Path

expected = {
    "reconstruir168": Path(os.environ["D"]) / "reto",
    "generar": Path.cwd(),
    "referencia": Path(os.environ["HIST239"]),
}
for name, folder in expected.items():
    assert Path(find_spec(name).origin).parent == folder, name
END
    exec "$P" -Bu -m referencia
) >"$W/ref.log" 2>&1 &
pids=$!
for k in 173 deriva estres; do
    "$P" -Bu -m preparar "$k" >"$W/preparar-$k.log" 2>&1 &
    pids="$pids $!"
done
for n in 174 180 186 192 198 204 210 216; do
    export PYTHONPATH="$R/Research/Ciclos$n:$PYTHONPATH"
done
"$P" -Bu previos263.py >"$W/previo.log" 2>&1 &
pids="$pids $!"
for pid in $pids; do wait "$pid"; done
