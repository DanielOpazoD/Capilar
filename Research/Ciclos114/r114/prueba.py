import numpy as np
from cruce import veto

proposals = [1, 1, 1, 1, 1, 1, None]
origin = [1, None, None, 1, 1, None, None]
anchor = [1, 1, 1, 1, None, None, None]
score = np.array([0.34, 0.34, 0.50, 0.05, 0.45, 0.61, 0.11])
curve = np.broadcast_to(score[:, None], (7, 38))
np.testing.assert_equal(
    veto(origin, anchor, proposals, dict(curve=curve)),
    [False, True, False, True, True, False, False],
)
