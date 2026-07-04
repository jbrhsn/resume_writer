"""File input/output helpers."""

from __future__ import annotations

import os


def read_file(path: str) -> str:
    """Read and return the full text content of ``path``."""
    with open(path, "r") as file:
        return file.read()


def write_output(path: str, content: str) -> None:
    """Write ``content`` to ``path``, creating parent directories if needed."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w") as file:
        file.write(content)
