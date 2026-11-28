#!/usr/bin/env python
"""scholar-studio entry point: ``python cli.py <command> ...`` (see ``python cli.py -h``)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from studio_cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
