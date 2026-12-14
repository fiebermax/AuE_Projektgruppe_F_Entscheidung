"""Abschnitt 3: Die Regelimplementierung reproduziert die Rechenbeispiele aus Skript 310 (Folien 77–87)."""
import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
reg = importlib.import_module("06_regeln")

E = pd.DataFrame({"z1": [100, 60, 90], "z2": [30, 150, 180], "z3": [200, 110, 70]}, index=["A", "B", "C"])
P = pd.Series({"z1": 0.5, "z2": 0.2, "z3": 0.3})


@pytest.fixture(scope="module")
def t():
    return reg.regeln(E, P, 0.8, 0.5, 0.5)


def test_maximin_maximax(t):
    assert t["Maximin"].idxmax() == "C" and t["Maximax"].idxmax() == "A"


def test_hurwicz_folie_78(t):
    assert t["Hurwicz λ=0.8"].tolist() == pytest.approx([166, 132, 158])


def test_laplace_folie_80(t):
    assert t["Laplace"].round(2).tolist() == [110.00, 106.67, 113.33]


def test_savage_folie_81(t):
    assert t["Savage-Niehans (max. Bedauern)"].tolist() == [150, 90, 130]


def test_bayes_folie_82(t):
    assert t["Bayes (Erwartungswert)"].tolist() == pytest.approx([116, 93, 102])


def test_hodges_lehmann_folie_83(t):
    assert t["Hodges-Lehmann β=0.5"].tolist() == pytest.approx([73.0, 76.5, 86.0])


def test_mu_sigma_folie_85(t):
    assert t["σ"]["A"] == pytest.approx(61.0, abs=0.05)
    assert t["μ − 0.5·σ"]["A"] == pytest.approx(85.5, abs=0.05)


def test_hurwicz_kipppunkt_folie_79():
    # A: 30 + 170λ, C: 70 + 110λ → λ* = 2/3
    assert reg.schnitt(30, 200, 70, 180) == pytest.approx(2 / 3)


def test_evpi_folie_87():
    ew = E.mul(P, axis=1).sum(axis=1)
    assert (E.max(axis=0) * P).sum() - ew.max() == pytest.approx(30)
