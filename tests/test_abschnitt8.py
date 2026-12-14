"""Prüfungen Schritt 11/12 (K7): Schwellen am Datensatz, Szenarien, Wochenbericht."""
import importlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
st = importlib.import_module("11_steuerung")
wb = importlib.import_module("12_wochenbericht")


def test_kennzahl_entspricht_ersparnis_aus_schritt_4():
    d = st.wochenkennzahl()
    aw = pd.read_csv(ROOT / "data/processed/aktionen_wochen.csv", parse_dates=["woche"])
    a1 = aw[aw["aktion"] == "a1"].set_index("woche")["ersparnis_eur"]
    assert ((d["strom"] + d["personal"]) - a1.reindex(d.index)).abs().max() < 0.01


def test_szenarien_monoton_und_umkehr_wird_zurueckgenommen():
    sz = pd.read_csv(ROOT / "ergebnisse/steuerung_szenarien.csv").set_index("szenario")
    assert sz["ersparnis_eur_jahr_danach"].is_monotonic_decreasing      # Faktor 1 → −0,5
    assert not pd.isna(sz.loc["Tal kehrt sich um", "wochen_bis_ruecknahme"])
    assert sz.loc["Tal kehrt sich um", "verlust_mit_regel"] < sz.loc["Tal kehrt sich um", "verlust_ohne_regel"]
    assert pd.isna(sz.loc["wie gemessen", "wochen_bis_ruecknahme"])      # echte Daten: keine Rücknahme


def test_ampel_im_wochenbericht():
    idx = pd.date_range("2026-01-05", periods=10, freq="7D")
    s = {"fenster_wochen": 8, "ruecknahme_eur_woche": 0, "wechsel_schwelle_eur_jahr": 2000}
    beste = {"beste": 3, "vorteil_eur_jahr": 0.0}
    for werte, farbe in (([1000] * 10, "GRÜN"), ([500] * 10, "GELB"), ([-100] * 10, "ROT")):
        d = pd.DataFrame({"ersparnis": werte}, index=idx)
        assert farbe in wb.bericht(d, 695.0, s, beste)
