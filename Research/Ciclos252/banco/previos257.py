"""Generar las tres matrices con el lector histórico y cotejar con el contrato de 251."""

import time
from pathlib import Path

import prefijos
import previo239 as p

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build/ciclos252"
OLD = ROOT.parent / "ciclos234"


def main():
    assert __debug__
    assert p.W == OLD and prefijos.BANK == OLD / "banco/estres"
    p.W = ROOT
    prefijos.BANK = ROOT / "banco/estres"
    prefijos.HERE = HERE
    import verificar_previos as check

    check.PREVIOUS = ROOT.parent / "ciclos246"
    assert check.ROOT == ROOT and check.HERE == HERE
    p.torch.set_num_threads(1)
    p.torch.set_num_interop_threads(1)
    pending = {"173", "deriva", "estres"}
    report = {}
    deadline = time.monotonic() + 7200
    while pending:
        assert time.monotonic() < deadline
        for k in sorted(pending):
            if not (ROOT / "banco" / k / "Lecturas.json").exists():
                continue
            p.prepare(k)
            report[k] = check.check(k)
            print(k, "validado", report[k]["clips"], flush=True)
            pending.remove(k)
        if pending:
            time.sleep(3)
    assert sum(v["clips"] for v in report.values()) == 1920
    prefijos.write(HERE / "Previos.json", dict(sorted(report.items())))


if __name__ == "__main__":
    main()
