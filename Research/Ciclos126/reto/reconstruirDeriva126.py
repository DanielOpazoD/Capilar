"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir126
from cierreDeriva126 import plan, scene


def main():
    sys.addaudithook(reconstruir126.deny_reader_files)
    with (
        patch.object(reconstruir126, "BANKS", ("deriva",)),
        patch.object(reconstruir126, "scene", scene),
        patch.object(reconstruir126, "plan", plan),
    ):
        reconstruir126.main()


if __name__ == "__main__":
    main()
