"""Prüfungen Schritt 9 (K4): Bootstrap, Zustandsanzahl, Fensterlänge."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_bootstrap_intervalle_umschliessen_punktschaetzer():
    b = pd.read_csv(ROOT / "ergebnisse/methode_bootstrap.csv")
    r = pd.read_csv(ROOT / "ergebnisse/regeln.csv", index_col=0)["Bayes (Erwartungswert)"]
    for a in ("a1", "a2", "a3"):
        assert b[a].quantile(0.025) < r[a] < b[a].quantile(0.975)
    assert len(b) >= 1900                                    # kaum verworfene Stichproben


def test_zustandsanzahl_ein_zustand_ist_bezug():
    z = pd.read_csv(ROOT / "ergebnisse/methode_zustandsanzahl.csv")
    assert abs(z.loc[z["zustaende"] == 1, "r2_oos"].iloc[0]) < 1e-12
    assert (z["siege_a3_a0"] == 0).all()                    # Verlegen gewinnt bei jeder Zustandszahl
    assert z.loc[z["zustaende"] == 3, "min_wochen_je_zelle"].iloc[0] >= 30   # Mindestbedarf je Zelle, datenunabhängig


def test_fenster_16_entspricht_hauptlauf():
    f = pd.read_csv(ROOT / "ergebnisse/methode_fenster.csv")
    aw = pd.read_csv(ROOT / "data/processed/aktionen_wochen.csv")
    test = aw[(aw["periode"] == "test") & (aw["aktion"] == "a2")]["ersparnis_eur"].mean() * 52
    assert abs(f[(f["fenster"] == 16) & (f["periode"] == "test")]["a2"].iloc[0] - test) < 0.01
