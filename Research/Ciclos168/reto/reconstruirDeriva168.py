"""Repetir la referencia de deriva en un proceso aislado del lector y de los MP4."""

import sys
from unittest.mock import patch

import reconstruir168
from cierreDeriva168 import plan, scene


def main():
    sys.addaudithook(reconstruir168.deny_reader_files)
    with (
        patch.object(reconstruir168, "BANKS", ("deriva",)),
        patch.object(reconstruir168, "scene", scene),
        patch.object(reconstruir168, "plan", plan),
    ):
        reconstruir168.main()


if __name__ == "__main__":
    main()
