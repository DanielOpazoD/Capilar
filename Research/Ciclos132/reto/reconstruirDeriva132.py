"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir132
from cierreDeriva132 import plan, scene


def main():
    sys.addaudithook(reconstruir132.deny_reader_files)
    with (
        patch.object(reconstruir132, "BANKS", ("deriva",)),
        patch.object(reconstruir132, "scene", scene),
        patch.object(reconstruir132, "plan", plan),
    ):
        reconstruir132.main()


if __name__ == "__main__":
    main()
