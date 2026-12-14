"""Prüfungen Schritt 13 (K7): Entscheidungsbaum, Kipppunkt, FMEA."""
import importlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
w = importlib.import_module("13_wirtschaftlichkeit")


def test_baum_differenz_entspricht_formel():
    # Mit w = d gilt EW(B) − EW(A) = q·(R + E_BR) − P
    for q, R, P in ((0.05, 5000, 1000), (0.15, 15000, 2000), (0.3, 30000, 4000)):
        a, b, c = w.baum(N=60000, H=3, E_p=5000, E_br=2000, q=q, R=R, P=P, w=8, d=8)
        assert abs((b - a) - (q * (R + 2000) - P)) < 1e-6
        assert c == 0


def test_kipppunkt_macht_a_und_b_gleich():
    E_br, R, P = 2000, 15000, 2000
    q_stern = P / (R + E_br)
    a, b, _ = w.baum(N=60000, H=3, E_p=5000, E_br=E_br, q=q_stern, R=R, P=P, w=8, d=8)
    assert abs(a - b) < 1e-6


def test_fmea_rpz_und_sortierung():
    fm = pd.read_csv(ROOT / "ergebnisse/fmea.csv")
    assert (fm["RPZ"] == fm["B"] * fm["A"] * fm["E"]).all()
    assert fm["RPZ"].is_monotonic_decreasing
    assert fm[["B", "A", "E"]].isin(range(1, 11)).all().all()
