"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir156
from cierreDeriva156 import plan, scene


def main():
    sys.addaudithook(reconstruir156.deny_reader_files)
    with (
        patch.object(reconstruir156, "BANKS", ("deriva",)),
        patch.object(reconstruir156, "scene", scene),
        patch.object(reconstruir156, "plan", plan),
    ):
        reconstruir156.main()


if __name__ == "__main__":
    main()
