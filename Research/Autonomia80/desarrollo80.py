from control80 import HERE, HOME, ProcessPoolExecutor, csv, json, sample

if __name__ == "__main__":
    (HOME / "cal").mkdir(exist_ok=True)
    rows = [
        r
        for r in csv.DictReader(
            (HERE.parent / "Observacion78" / "Comparacion.csv").open()
        )
        if r["name"] in ("examen", "replica")
    ]
    assert len(rows) == 1200
    with ProcessPoolExecutor(5) as pool:
        for i, _ in enumerate(pool.map(sample, rows, chunksize=3), 1):
            if i % 120 == 0:
                print(i, flush=True)
    (HOME / "dev.json").write_text(json.dumps(rows))
