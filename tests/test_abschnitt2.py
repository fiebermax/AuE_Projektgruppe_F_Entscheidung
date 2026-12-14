"""Prüfungen Abschnitt 2: Feiertage, Personalkosten, Wochenplanung ohne Zukunftswissen, Matrix."""
import importlib
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
akt = importlib.import_module("04_aktionen")


def test_ostern_bekannte_daten():
    assert akt.ostersonntag(2025) == date(2025, 4, 20)
    assert akt.ostersonntag(2026) == date(2026, 4, 5)


def test_feiertage_bayern_2026():
    ft = akt.feiertage_bayern([2026])
    assert date(2026, 6, 4) in ft          # Fronleichnam
    assert date(2026, 8, 15) not in ft     # Mariä Himmelfahrt nur als Variante


def test_wochenplanung_ohne_zukunftswissen():
    # Synthetisch: 20 Montage; bis zum Stichtag ist 3 Uhr billig, danach 22 Uhr. Der Plan darf das nicht wissen.
    montage = pd.date_range("2025-01-06", periods=20, freq="7D")
    zeilen = []
    for i, m in enumerate(montage):
        for h in (22, 3):
            billig = (h == 3) if i < 18 else (h == 22)
            zeilen.append({"nacht": m, "start_h": h, "kosten_eur": 100 if billig else 500})
    plan = akt.wochenplan(pd.DataFrame(zeilen), fenster=4, ersatz=3)
    assert plan[montage[18]] == 3          # Stichtag Donnerstag davor kennt nur die alten Nächte


def test_matrix_a0_null_und_a3_dominiert():
    e = pd.read_csv(ROOT / "ergebnisse/matrix.csv", index_col=0)
    assert (e.loc["a0"] == 0).all()
    assert (e.loc["a1"] >= e.loc["a3"]).all()
