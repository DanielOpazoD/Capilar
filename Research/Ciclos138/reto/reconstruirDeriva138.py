"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir138
from cierreDeriva138 import plan, scene


def main():
    sys.addaudithook(reconstruir138.deny_reader_files)
    with (
        patch.object(reconstruir138, "BANKS", ("deriva",)),
        patch.object(reconstruir138, "scene", scene),
        patch.object(reconstruir138, "plan", plan),
    ):
        reconstruir138.main()


if __name__ == "__main__":
    main()
