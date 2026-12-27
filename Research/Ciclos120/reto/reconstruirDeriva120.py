"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir120
from cierreDeriva120 import plan, scene


def main():
    sys.addaudithook(reconstruir120.deny_reader_files)
    with (
        patch.object(reconstruir120, "BANKS", ("deriva",)),
        patch.object(reconstruir120, "scene", scene),
        patch.object(reconstruir120, "plan", plan),
    ):
        reconstruir120.main()


if __name__ == "__main__":
    main()
