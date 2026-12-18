"""Distinguir una denegación del juez de una cifra emitida por el juez.

En el archivo congelado de B, el texto «juez de color» designa tanto una
denegación como una autorización. Solo las autorizaciones tienen un tiempo.
Distinguirlas antes de listar los candidatos de C no cambia ningún resultado
de B ni los umbrales de C. El fichero de B mantiene la etiqueta original.
"""

from unittest.mock import patch

import evaluar_c75
from evaluar_b75 import judge


def unambiguous(group):
    rows = judge(group)
    for row in rows:
        if row["new"] is None and row["why"] == "juez de color":
            row["why"] = "rechazo del juez de color"
    return rows


if __name__ == "__main__":
    with patch.object(evaluar_c75, "judge", unambiguous):
        evaluar_c75.main()
