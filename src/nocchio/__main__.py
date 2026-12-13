"""Nocchio application entry point."""

import sys

from nocchio.application import NocchioApplication


def main() -> int:
    """Run the Nocchio application."""
    app = NocchioApplication()
    return app.run(sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
