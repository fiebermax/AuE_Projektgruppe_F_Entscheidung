"""Prüfungen Schritt 7 (K2): Datengüte, Kette auf gestörten Daten, fehlende Stunde bei Zeitumstellung."""
import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
akt = importlib.import_module("04_aktionen")
dg = importlib.import_module("07_datenguete")


def test_kette_ohne_stoerung_reproduziert_matrix():
    # Die schnelle Kette in 07 muss ohne Störung exakt das Ergebnis von 05/06 liefern
    p = dg.params()
    pr = dg.vorbereiten(p)
    n, idx = dg.bloecke(pr, p)
    r = dg.kette(n, idx, pr["preis_eur_mwh"].to_numpy(), p)
    t = pd.read_csv(ROOT / "ergebnisse/regeln.csv", index_col=0)["Bayes (Erwartungswert)"]
    for a in ("a1", "a2", "a3"):
        assert abs(r[f"ew_{a}"] - t[a]) <= 1.0
    assert r["fest"] == 3 and r["kern_haelt"]


def test_fehlende_stunde_maerz_wird_naechste_stunde():
    # Nacht 29.03.2025 (Umstellung auf Sommerzeit): kein „2 Uhr“. Feste Uhrzeit 2 muss auf 3 Uhr ausweichen,
    # statt die Kette abbrechen zu lassen; andere Nächte bleiben bei 2 Uhr.
    naechte = pd.date_range("2025-03-03", "2025-03-30")
    umstellung = pd.Timestamp("2025-03-29")
    zeilen = []
    for nacht in naechte:
        for h in (22, 23, 0, 1, 2, 3, 4):
            if nacht == umstellung and h == 2:
                continue
            lokal = (nacht + pd.Timedelta(hours=h if h >= 22 else h + 24)).tz_localize(
                "Europe/Berlin", nonexistent="shift_forward")
            zeilen.append({"nacht": nacht, "start_h": h, "start_utc": lokal.tz_convert("UTC"),
                           "kosten_eur": 100.0 if h == 2 else 500.0})
    n = pd.DataFrame(zeilen)
    p = dg.params()
    p = {**p, "aktionen": {**p["aktionen"], "a1_fest_start_h": 2, "a2_fenster_wochen": 1}}
    w = pd.DataFrame({"woche": pd.date_range("2025-03-03", periods=4, freq="7D"),
                      "periode": "test", "zustand": "mittel"})
    an, _, _ = akt.aktionen(n, w, p)
    a1 = an[an["aktion"] == "a1"].set_index("nacht")["start_h"]
    assert a1[umstellung] == 3
    assert a1[pd.Timestamp("2025-03-28")] == 2


def test_datenguete_ergebnisse_plausibel():
    t = pd.read_csv(ROOT / "ergebnisse/datenguete_szenarien.csv")
    assert set(t["gruppe"]) >= {"Basis", "Preisrauschen", "Strommenge", "Reinigungsdauer", "Fehlende Nächte"}
    # Strommenge skaliert nur den Strom: a1 ist bei halber Menge knapp halb so groß wie in der Basis
    b = t[t["gruppe"] == "Basis"]["ew_a1"].iloc[0]
    h = t[t["szenario"].str.contains("0,50")]["ew_a1"].iloc[0]
    assert 0.45 < h / b < 0.55
    assert np.isfinite(t[["ew_a1", "ew_a2", "ew_a3"]].to_numpy()).all()
