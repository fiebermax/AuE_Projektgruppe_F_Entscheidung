"""Prüfungen Schritt 10 (K6): Stunde je Jahr, Monte-Carlo, deutsches Zahlenformat."""
import importlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
regeln = importlib.import_module("06_regeln")


def test_status_quo_spart_nichts_gegen_sich_selbst():
    sj = pd.read_csv(ROOT / "ergebnisse/pruefung_stunde_jahr.csv", index_col=0)
    assert (sj["22"].abs() < 1e-6).all()


def test_monte_carlo_a1_spart_immer_und_hat_volle_groesse():
    mc = pd.read_csv(ROOT / "ergebnisse/pruefung_monte_carlo.csv")
    assert len(mc) == 10_000
    assert (mc["a1"] > 0).all()
    assert mc["anteil"].between(0, 0.25).all()


def test_prozent_und_zahlen_deutsch():
    assert regeln.pct(0.054, 1) == "5,4 %"
    assert regeln.de(1234.5, 1) == "1.234,5"
