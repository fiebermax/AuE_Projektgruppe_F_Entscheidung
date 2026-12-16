"""Prüfungen Schritt 19 (R3): Merkmal Tal-Lage und Schnittstelle Matrix → Zielsystem."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _kz():
    return pd.read_csv(ROOT / "ergebnisse/tallage.csv").set_index("kennzahl")["wert"]


def test_tallage_erklaert_testwochen_besser_als_regime():
    k = _kz()
    assert k["r2_test_tallage"] > k["r2_test_regime"]
    assert k["vorsprung_ci_unten"] > 0                  # Vorsprung im Block-Bootstrap gesichert
    assert k["steigung_eur_woche"] > 0                  # Tal oft bei 3 Uhr → fest liegt vorn


def test_tallage_aus_vorwoche_nicht_nutzbar():
    k = _kz()
    assert abs(k["r_vorwoche_d"]) < 0.2                 # Wochenplanung kann die Tal-Lage nicht vorab nutzen


def test_zielsystem_haelt_bei_unsicherheit_der_matrix():
    k = _kz()
    assert k["ahp_a1_anteil"] == 1.0 and k["scoring_a1_anteil"] == 1.0
    assert k["ahp_abstand_min"] > 0.1
