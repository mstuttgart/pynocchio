"""Exercise catalog lookup without a display or an installed application."""

import gettext
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_brazilian_portuguese_catalog(tmp_path: Path) -> None:
    catalog = tmp_path / "pt_BR/LC_MESSAGES/gibi.mo"
    catalog.parent.mkdir(parents=True)
    subprocess.run(["msgfmt", "--check", "-o", catalog, ROOT / "po/pt_BR.po"], check=True)

    translate = gettext.translation("gibi", tmp_path, languages=["pt_BR"]).gettext
    assert translate("Fit to Window") == "Ajustar à janela"
    assert translate("Open Comic") == "Abrir quadrinho"
    assert translate("Could not open this comic") == "Não foi possível abrir este quadrinho"
    assert translate("Could not read this page") == "Não foi possível ler esta página"
    assert translate("About Gibi") == "Sobre o Gibi"

    # GTK ignores LANGUAGE when LC_ALL selects the C locale.
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), GIBI_LOCALEDIR=str(tmp_path))
    env.update(LC_ALL="C", LANGUAGE="pt_BR")
    result = subprocess.check_output(
        [sys.executable, "-c", "from gibi.i18n import _; print(_('Fit to Window'))"],
        env=env,
        text=True,
    )

    assert result.strip() == "Fit to Window"
