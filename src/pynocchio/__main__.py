"""Pynocchio application entry point."""

import os
import sys

from gi.repository import Gio

from pynocchio import i18n  # noqa: F401

resource_file = os.environ.get(
    "PYNOCCHIO_RESOURCE_FILE",
    "build/pynocchio.gresource",
)

resource = Gio.Resource.load(resource_file)
Gio.resources_register(resource)

from pynocchio.application import PynocchioApplication  # noqa: E402


def main() -> int:
    """Run the Pynocchio application."""

    app = PynocchioApplication()

    return app.run(sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
