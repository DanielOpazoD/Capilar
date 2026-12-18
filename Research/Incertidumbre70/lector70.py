"""Lector local de investigación. El servicio real conserva la decisión previa."""

from lector_b69 import LectorB69

from bandas70 import components, intervals
from inferir70 import load, predict
from politica70 import checked, decide, expanded, profile


class Lector70(LectorB69):
    def __init__(self, device="cpu"):
        super().__init__(device)
        self.policy = checked()
        self.ensemble = load(device)
        self.enabled = False

    def observar(self, t, x, *, touch=None, hz=30):
        result = super().observar(t, x, touch=touch, hz=hz)
        if "obs" not in result:
            return result
        s = predict(self.ensemble, result["obs"])[0]
        bands = intervals(components(s), self.policy["calibration"])
        proposal, why = decide(result["vote"], s, self.policy)
        a = profile(result["vote"], s)
        result["conditional"] = intervals(expanded(a, s), self.policy["tier"]) if a["tier"] else None
        result.update(signal=s, intervals=bands, proposal=proposal, why=why, previous=result["event"])
        if result["event"] is None:
            result.update(event=proposal, reason=why)
        return result

    def medir(self, frames, tiempos, *, previo):
        return previo
