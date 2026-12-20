"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir144
from cierreDeriva144 import plan, scene


def main():
    sys.addaudithook(reconstruir144.deny_reader_files)
    with (
        patch.object(reconstruir144, "BANKS", ("deriva",)),
        patch.object(reconstruir144, "scene", scene),
        patch.object(reconstruir144, "plan", plan),
    ):
        reconstruir144.main()


if __name__ == "__main__":
    main()
