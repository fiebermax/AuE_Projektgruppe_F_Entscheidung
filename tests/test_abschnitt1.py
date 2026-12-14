"""Prüfungen der Datenannahmen für Abschnitt 1 (Daten, Nächte, Zustände)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


@pytest.fixture(scope="module")
def preise():
    return pd.read_csv(ROOT / "data/processed/preise.csv", parse_dates=["ts_utc"])


@pytest.fixture(scope="module")
def naechte():
    return pd.read_csv(ROOT / "data/processed/naechte.csv")


def test_stundenraster_lueckenlos(preise):
    d = preise["ts_utc"].sort_values().diff().dropna()
    assert (d == pd.Timedelta(hours=1)).all()


def test_preise_in_boersengrenzen(preise):
    assert preise["preis_eur_mwh"].between(-500, 5000).all()


def test_jede_nacht_hat_22_und_3_uhr(naechte):
    for h in (22, 3):
        assert (naechte.groupby("nacht")["start_h"].apply(lambda s: h in set(s))).all()


def test_maerz_umstellung_ohne_2_uhr(naechte):
    # 30.03.2025: Uhr springt 2 → 3, kein Block startet um 2 Uhr; 0 Uhr gehört zur Nacht vom 29.03.
    n = naechte[naechte["nacht"] == "2025-03-29"]
    assert set(n["start_h"]) == {22, 23, 0, 1, 3, 4}


def test_oktober_umstellung_neun_stunden(naechte):
    n = naechte[naechte["nacht"] == "2025-10-25"]
    assert n["stunden_nacht"].iloc[0] == 9


def test_rechenbeispiel_nacht(naechte):
    # Handrechnung 12.03.2025: 4 MW × (96,71 + 98,35) €/MWh = 780,24 €
    k = naechte[(naechte["nacht"] == "2025-03-12") & (naechte["start_h"] == 3)]["kosten_eur"].iloc[0]
    assert k == pytest.approx(780.24, abs=0.01)


def test_zustaende_vollstaendig():
    w = pd.read_csv(ROOT / "data/processed/wochen.csv")
    assert set(w["zustand"]) <= {"niedrig", "mittel", "hoch"}
    assert (w["naechte"] == 7).all()
