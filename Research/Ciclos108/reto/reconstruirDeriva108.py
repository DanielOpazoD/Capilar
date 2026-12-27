"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir108
from cierreDeriva108 import plan, scene


def main():
    sys.addaudithook(reconstruir108.deny_reader_files)
    with (
        patch.object(reconstruir108, "BANKS", ("deriva",)),
        patch.object(reconstruir108, "scene", scene),
        patch.object(reconstruir108, "plan", plan),
    ):
        reconstruir108.main()


if __name__ == "__main__":
    main()
