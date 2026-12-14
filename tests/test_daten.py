"""Automatisierte Tests der Datenannahmen und Schnittstellen (K5).

Jede Datei aus src/schnittstellen.py wird geprüft: genau die dokumentierten Spalten, eindeutiger Schlüssel,
keine leeren Werte, Wertebereiche und Rechenidentitäten.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from schnittstellen import SCHEMA  # noqa: E402

P = yaml.safe_load(open(ROOT / "params.yaml", encoding="utf-8"))


@pytest.mark.parametrize("datei", list(SCHEMA))
def test_schnittstelle_spalten_schluessel_vollstaendig(datei):
    d = pd.read_csv(ROOT / datei)
    assert list(d.columns) == list(SCHEMA[datei]["spalten"]), f"Spalten von {datei} weichen von der Doku ab"
    assert not d.duplicated(SCHEMA[datei]["schluessel"]).any(), f"Schlüssel in {datei} nicht eindeutig"
    assert not d.isna().any().any(), f"leere Werte in {datei}"


def test_preise_zwei_nachkommastellen():
    p = pd.read_csv(ROOT / "data/processed/preise.csv")["preis_eur_mwh"]
    assert np.allclose(p, p.round(2))


def test_naechte_bloecke_und_kosten():
    n = pd.read_csv(ROOT / "data/processed/naechte.csv")
    assert set(n["start_h"]) <= {22, 23, 0, 1, 2, 3, 4}
    assert n["stunden_nacht"].between(7, 9).all()
    je = n.groupby("nacht").size()
    assert je.between(6, 7).all()                               # 7 Blöcke, Märznacht 6
    r = P["reinigung"]
    erwartet = r["leistung_mw"] * r["dauer_h"] * n["preis_mittel"] * r["spot_anteil_nacht"]
    assert np.allclose(n["kosten_eur"], erwartet, atol=0.01)


def test_spreizung_nie_negativ():
    m = pd.read_csv(ROOT / "data/processed/nacht_merkmale.csv")
    assert (m["spreizung_eur_mwh"] >= -1e-9).all()
    assert (m["kosten_min"] <= m["kosten_status_quo"] + 1e-9).all()


def test_wochen_voll_und_zustaende():
    w = pd.read_csv(ROOT / "data/processed/wochen.csv", parse_dates=["woche"])
    assert (w["naechte"] == 7).all()
    assert (w["woche"].dt.weekday == 0).all()
    assert set(w["zustand"]) == {"niedrig", "mittel", "hoch"}
    assert set(w["periode"]) == {"training", "test", "stresstest"}
    tr = w[w["periode"] == "training"]["zustand"].value_counts(normalize=True)
    assert tr.between(0.30, 0.37).all()                         # Terzile des Trainings


def test_aktionen_rechenidentitaeten():
    aw = pd.read_csv(ROOT / "data/processed/aktionen_wochen.csv")
    assert (aw.groupby("woche")["aktion"].nunique() == 4).all()
    assert np.allclose(aw["gesamt_eur"], aw["strom_eur"] + aw["personal_eur"] + aw["bereitschaft_eur"])
    assert np.allclose(aw.loc[aw["aktion"] == "a0", "ersparnis_eur"], 0)
    assert (aw.loc[aw["aktion"] != "a3", "bereitschaft_eur"] == 0).all()
    an = pd.read_csv(ROOT / "data/processed/aktionen_naechte.csv")
    assert (an.loc[an["aktion"] == "a0", "start_h"] == P["reinigung"]["status_quo_start_h"]).all()


def test_wahrscheinlichkeiten_summe_eins():
    p = pd.read_csv(ROOT / "ergebnisse/wahrscheinlichkeiten.csv")["p"]
    assert abs(p.sum() - 1) < 1e-9 and (p > 0).all()


def test_annahmen_in_ihren_spannen():
    q, a = P["personal"], P["aktionen"]
    assert 2 <= q["personen"] <= 4 and 30 <= q["stundensatz_eur"] <= 45
    assert 0 <= a["a3_bereitschaft_anteil"] <= 0.25
    assert P["reinigung"]["fenster_start_h"] == 22 and P["reinigung"]["fenster_ende_h"] == 6
