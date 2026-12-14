"""Prüfungen Schritt 8 (K3): Merkmalsvergleich mit Holdout, Krisenszenario."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_holdout_r2_kein_zustand_ist_null_und_unser_merkmal_vorn():
    h = pd.read_csv(ROOT / "ergebnisse/merkmal_holdout.csv")
    for a, d in h.groupby("aktion"):
        d = d.set_index("merkmal")
        assert abs(d.loc["kein Zustand", "r2_oos"]) < 1e-12          # Bezugsgröße per Definition 0
        assert d["r2_oos"].idxmax() == "Nachtspreizung (unser Merkmal)"
        assert (d["rmse_test"] > 0).all()


def test_holdout_nutzt_nur_trainingsgrenzen():
    # Ein Merkmal mit Grenzen aus dem Test müsste im Test mindestens so gut passen; R²_oos darf R² im Test
    # darum nicht deutlich übersteigen (sonst wären Testdaten in die Grenzen geflossen)
    h = pd.read_csv(ROOT / "ergebnisse/merkmal_holdout.csv")
    assert (h["r2_oos"] <= h["r2_test_in"] + 1e-9).all()
