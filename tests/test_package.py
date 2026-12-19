"""Tests for the Pynocchio package."""

import os
import subprocess
import sys
from pathlib import Path


def test_package_import_does_not_load_gtk() -> None:
    """Importing the package must not load graphical dependencies."""
    source_dir = Path(__file__).resolve().parents[1] / "src"

    env = {
        **os.environ,
        "PYTHONPATH": str(source_dir),
    }

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; import pynocchio; assert 'gi' not in sys.modules",
        ],
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    assert result.returncode == 0, result.stderr
