from entrenar157 import prepare, train
import torch
from pathlib import Path

torch.set_num_threads(3)
bank = prepare("cpu", Path(__file__).resolve().parents[3] / "build/ciclos156/157")
for j in (0, 3, 6, 9):
    _, result = train(j, bank, "cpu", steps=4, batch=48)
    print(j, result["parameters"], result["history"][-1])
