"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir162
from cierreDeriva162 import plan, scene


def main():
    sys.addaudithook(reconstruir162.deny_reader_files)
    with (
        patch.object(reconstruir162, "BANKS", ("deriva",)),
        patch.object(reconstruir162, "scene", scene),
        patch.object(reconstruir162, "plan", plan),
    ):
        reconstruir162.main()


if __name__ == "__main__":
    main()
