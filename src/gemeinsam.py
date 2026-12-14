"""Gemeinsame Hilfen: Pfade, Parameter, Zeitzonen."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TZ = "Europe/Berlin"


def params() -> dict:
    with open(ROOT / "params.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def pfad(*teile) -> Path:
    p = ROOT.joinpath(*teile)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def de(x, nk=0):
    """Zahl im deutschen Format: Tausenderpunkt, Dezimalkomma."""
    return f"{x:,.{nk}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, nk=0):
    """Anteil im deutschen Format: 0,054 → „5,4 %“."""
    return f"{de(100 * x, nk)} %"
