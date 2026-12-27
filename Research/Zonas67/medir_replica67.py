"""Evaluar la réplica adicional con los mismos archivos congelados y sin ajuste."""

from unittest.mock import patch

import torch

import ancla67
import banco67 as b
import estabilidad67
import evaluar67
import inferir67
import referencia67
import registro67
import seguimiento67
from replica67 import IDS


def main():
    k = "replica"
    with patch.dict(b.SETS, replica=(IDS.start, len(IDS))):
        torch.set_num_threads(3)
        referencia67.run(k)
        models = [inferir67.load(i) for i in range(3)]
        inferir67.predict(k, models)
        inferir67.predict(k, models, True)
        registro67.bank(k)
        evaluar67.evaluate(k)
        estabilidad67.evaluate(k)
        b.save(b.ROOT / "replica-ancla.json", ancla67.origin(k))
        seguimiento67.score(k)
        seguimiento67.score(k, True)


if __name__ == "__main__":
    main()
