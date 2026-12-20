"""Use the same catalog for Python and GTK templates."""

import gettext
import locale
import os
from pathlib import Path

DOMAIN = "pynocchio"
localedir = str(Path(os.environ.get("PYNOCCHIO_LOCALEDIR", "build/po")).resolve())

try:
    messages = locale.setlocale(locale.LC_MESSAGES, "")
except locale.Error:
    messages = locale.setlocale(locale.LC_MESSAGES, "C")

locale.bindtextdomain(DOMAIN, localedir)

# GNU gettext ignores LANGUAGE in the C locale, including C.UTF-8.
_ = gettext.translation(
    DOMAIN,
    localedir,
    languages=["C"] if messages.split(".")[0] == "C" else None,
    fallback=True,
).gettext
