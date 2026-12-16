"""Nocchio application entry point."""

import os
import sys

from gi.repository import Gio

from nocchio.application import NocchioApplication

# register resources
resource_file = os.environ.get(
    "NOCCHIO_RESOURCE_FILE",
    "build/nocchio.gresource",
)

resource = Gio.Resource.load(resource_file)
Gio.resources_register(resource)


def main() -> int:
    """Run the Nocchio application."""

    app = NocchioApplication()
    return app.run(sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
