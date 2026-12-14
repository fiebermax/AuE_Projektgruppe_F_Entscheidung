"""Prüfungen Schritt 14 (D/F): AHP, Nutzenfunktion, Halbierungsmethode, Kriterien."""
import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
z = importlib.import_module("14_ziele")


def test_ahp_konsistente_matrix_trifft_gewichte():
    soll = np.array([0.5, 0.3, 0.2])
    m = soll[:, None] / soll[None, :]                     # perfekt konsistent
    w, lam, ci, cr = z.ahp(m)
    assert np.allclose(w, soll, atol=1e-9)
    assert abs(lam - 3) < 1e-9 and abs(cr) < 1e-9


def test_ahp_vorschlag_ist_konsistent():
    p = yaml.safe_load(open(ROOT / "params.yaml", encoding="utf-8"))["ziele"]
    w, _, _, cr = z.ahp(p["ahp"])
    assert cr <= 0.1
    assert abs(w.sum() - 1) < 1e-9
    assert len(w) == len(p["kriterien"])
    assert abs(sum(p["scoring_gewichte"]) - 1) < 1e-9


def test_nutzen_ist_normiert_und_konkav():
    lo, hi = 0.0, 100.0
    for rho in (10.0, 100.0, np.inf):
        assert abs(z.nutzen(lo, lo, hi, rho)) < 1e-12
        assert abs(z.nutzen(hi, lo, hi, rho) - 1) < 1e-12
    # risikoscheu: Mitte hat Nutzen über 0,5; risikoneutral genau 0,5
    assert z.nutzen(50.0, lo, hi, 20.0) > 0.5
    assert abs(z.nutzen(50.0, lo, hi, np.inf) - 0.5) < 1e-12


def test_halbierungsmethode_findet_bekanntes_rho():
    lo, hi, rho = -62.0, 93809.0, 20000.0
    # Sicherheitsäquivalent der 50/50-Lotterie bei bekanntem ρ
    se = lo - rho * np.log(1 - 0.5 * (1 - np.exp(-(hi - lo) / rho)))
    assert abs(z.rho_aus_sicherheitsaequivalent(se, lo, hi) - rho) / rho < 1e-6
    assert np.isinf(z.rho_aus_sicherheitsaequivalent((lo + hi) / 2, lo, hi))


def test_kriterien_puffer_und_nachtbelastung():
    naechte = pd.to_datetime(["2025-01-06", "2025-01-07", "2025-01-08"])
    an = pd.DataFrame({"nacht": list(naechte) * 2, "woche": pd.Timestamp("2025-01-06"),
                       "aktion": ["a0"] * 3 + ["a1"] * 3, "start_h": [22] * 3 + [3] * 3})
    wo = pd.DataFrame({"woche": [pd.Timestamp("2025-01-06")], "periode": ["test"], "zustand": ["mittel"]})
    k = z.kriterien(an, wo, {"a0": 0.0, "a1": 1.0}, {})
    assert k["a0"]["Hygiene-Puffer"] == 6 and k["a1"]["Hygiene-Puffer"] == 1   # Ende 24 bzw. 5 Uhr, Start 6 Uhr
    assert k["a0"]["Nachtbelastung"] == 0 and k["a1"]["Nachtbelastung"] == 2   # 3–5 Uhr liegt ganz in 0–5 Uhr
    assert k["a0"]["Planbarkeit"] == 1 and k["a1"]["Planbarkeit"] == 1


def test_varianten_halten_mindestpuffer():
    tab = pd.read_csv(ROOT / "ergebnisse" / "ziele_kriterien.csv", index_col=0)
    spalte = "Puffer unter Minimum (Anteil Nächte)"
    assert tab.loc["a2'", spalte] == 0 and tab.loc["a3'", spalte] == 0
    assert tab.loc["a1", spalte] == 0
    # Startverbot nach 3 Uhr kostet a2 kaum etwas (unter 1 %)
    assert tab.loc["a2'", "Ersparnis"] >= 0.99 * tab.loc["a2", "Ersparnis"]


def test_hygiene_ist_mindestanforderung_und_nicht_gewichtet():
    """Der Hygiene-Puffer darf nicht zugleich Nebenbedingung und gewichtetes Kriterium sein (Doppelzählung)."""
    p = yaml.safe_load(open(ROOT / "params.yaml", encoding="utf-8"))["ziele"]
    assert "Hygiene-Puffer" not in p["kriterien"]
    assert p["mindestpuffer_h"] >= 1
    w5, _, _, cr5 = z.ahp(p["ahp_mit_puffer"])
    assert len(w5) == len(p["kriterien_mit_puffer"]) and cr5 <= 0.1
