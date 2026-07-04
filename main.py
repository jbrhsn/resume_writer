"""Compatibility shim: ``python main.py`` still runs the app.

The implementation now lives in the ``resume_writer`` package under ``src/``.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from resume_writer.cli import main

if __name__ == "__main__":
    main()
