"""Gibi application entry point."""

import os
import sys

from gi.repository import Gio

from gibi import i18n  # noqa: F401

resource_file = os.environ.get(
    "GIBI_RESOURCE_FILE",
    "build/gibi.gresource",
)

resource = Gio.Resource.load(resource_file)
Gio.resources_register(resource)

from gibi.application import GibiApplication  # noqa: E402


def main() -> int:
    """Run the Gibi application."""

    app = GibiApplication()

    return app.run(sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
