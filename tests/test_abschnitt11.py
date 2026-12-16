"""Prüfungen Schritt 17 und 18 (R3): Sensitivität der Wahl und Wochendifferenzen vor dem Test."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _kz():
    return pd.read_csv(ROOT / "ergebnisse/sensitivitaet.csv").set_index("kennzahl")["wert"]


def test_sensitivitaet_folienwerte():
    k = _kz()
    assert abs(k["a1_minus_a2_ew"] - 159.4) < 1            # Folie A22b: +159 €/a
    assert abs(k["q_kipp_niedrig"] - 0.482) < 0.001         # Kipppunkt 48 %
    assert k["q_kipp_niedrig"] > k["q_heute_niedrig"]       # heute liegt a1 vorn


def test_zellfehler_klein_gegen_ersparnis():
    k = _kz()
    for z in ["niedrig", "mittel", "hoch"]:
        assert 400 < k[f"zellfehler_{z}"] < 600              # „≈ 460 €“ auf A22b
        assert k[f"zellfehler_anteil_{z}"] < 0.02            # unter 2 % der Zelle: nicht trennbar


def test_taeglich_ueberall_hinter_fest():
    k = _kz()
    for z in ["niedrig", "mittel", "hoch"]:
        assert k[f"abstand_a1_a3_{z}"] > 33_000


def test_wochendifferenzen_blocklaenge_aendert_aussage_nicht():
    w = pd.read_csv(ROOT / "ergebnisse/wochendifferenzen.csv")
    e = w[w["reihe"] == "a1_minus_a0"]
    assert (e["ci_unten"] > 0).all()                         # Verlegen spart bei jeder Blocklänge
    assert 4 <= e["reichweite"].iloc[0] <= 8                 # Abhängigkeit im Bereich der Faustregel
    d = w[w["reihe"] == "a1_minus_a2"]
    assert ((d["ci_unten"] < 0) & (d["ci_oben"] > 0)).all()  # fest/wöchentlich bei jeder Blocklänge offen
