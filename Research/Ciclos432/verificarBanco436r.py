import json
import sys

from banco436r import (
    GROUPS,
    ROOT,
    cache,
    design,
    factors,
    inputs,
    profiles,
    verify_identity,
)


def audit436r(check_inputs=True):
    """Auditar los bytes y las entradas de 436R sin leer salidas de los motores."""
    from unittest.mock import patch

    import banco436 as original
    import pruebas436b as tests

    rows = []
    for tag, group in GROUPS.items():
        for seed, previous in zip(group, original.GROUPS[tag], strict=True):
            assert design(seed) == original.design(previous)
            assert factors(seed) == original.factors(previous)
            rows.extend(json.loads((ROOT / f"meta/{seed}.json").read_text()))

    # Solo se cambia el ámbito de las pruebas en este proceso.
    with patch.multiple(
        tests,
        ROOT=ROOT,
        GROUPS=GROUPS,
        verify_identity=verify_identity,
        design=design,
        factors=factors,
    ):
        report = tests.audit()
        report["previous"]["exam436"] = tests.independent(
            rows,
            original.ROOT,
            (*original.GROUPS["examen"], *original.GROUPS["replica"]),
            20,
        )
        if check_inputs:
            with patch.multiple(
                original, cache=cache, inputs=inputs, profiles=profiles
            ):
                report["profiles"] = tests.verify_profiles()
    return report


if __name__ == "__main__":
    verify = sys.argv[1:] == ["--profiles"]
    assert verify or not sys.argv[1:]
    report = audit436r(verify)
    print(json.dumps(report, indent=2, allow_nan=False))
