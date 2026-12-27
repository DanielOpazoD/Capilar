import sys
from pathlib import Path
import torch

root = Path(__file__).resolve().parent
k = int(sys.argv[1])
sys.path.insert(0, str(root / f"r{k}"))
script = __import__(f"entrenar{k}")
where = root.parents[1] / f"build/ciclos102/{k}"
data = script.prepare("cpu", where)
torch.set_num_threads(1)
for family in (0, 3, 6, 9):
    state, card = script.train(family, data, "cpu", steps=2)
    print(k, family, card["history"][-1], flush=True)
