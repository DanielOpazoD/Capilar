"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir150
from cierreDeriva150 import plan, scene


def main():
    sys.addaudithook(reconstruir150.deny_reader_files)
    with (
        patch.object(reconstruir150, "BANKS", ("deriva",)),
        patch.object(reconstruir150, "scene", scene),
        patch.object(reconstruir150, "plan", plan),
    ):
        reconstruir150.main()


if __name__ == "__main__":
    main()
