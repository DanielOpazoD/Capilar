"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir102
from cierreDeriva102 import plan, scene


def main():
    sys.addaudithook(reconstruir102.deny_reader_files)
    with (
        patch.object(reconstruir102, "BANKS", ("deriva",)),
        patch.object(reconstruir102, "scene", scene),
        patch.object(reconstruir102, "plan", plan),
    ):
        reconstruir102.main()


if __name__ == "__main__":
    main()
