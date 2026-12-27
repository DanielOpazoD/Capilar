"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir114
from cierreDeriva114 import plan, scene


def main():
    sys.addaudithook(reconstruir114.deny_reader_files)
    with (
        patch.object(reconstruir114, "BANKS", ("deriva",)),
        patch.object(reconstruir114, "scene", scene),
        patch.object(reconstruir114, "plan", plan),
    ):
        reconstruir114.main()


if __name__ == "__main__":
    main()
