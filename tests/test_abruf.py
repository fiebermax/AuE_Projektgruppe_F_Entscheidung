"""Abruf neuer Daten ohne Netz geprüft (K5): neue Woche, unveränderte Woche, nachträglich ergänzte Woche."""
import hashlib
import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
abruf = importlib.import_module("00_abruf")
daten = importlib.import_module("01_daten")

W1 = int(pd.Timestamp("2026-11-02", tz="Europe/Berlin").tz_convert("UTC").timestamp() * 1000)
W2 = int(pd.Timestamp("2026-11-09", tz="Europe/Berlin").tz_convert("UTC").timestamp() * 1000)


def woche(ts, stunden, preis=50.0):
    reihe = [[ts + h * 3_600_000, (preis if h < stunden else None)] for h in range(168)]
    return json.dumps({"meta_data": {"version": 1, "created": ts}, "series": reihe}).encode()


def fake(dateien):
    def holen(url):
        name = url.rsplit("/", 1)[1]
        if name.startswith("index_"):
            return json.dumps({"timestamps": [W1, W2]}).encode()
        return dateien[name]
    return holen


def test_abruf_neu_gleich_ersetzt(tmp_path):
    jetzt = datetime(2026, 11, 12, 12, tzinfo=timezone.utc)
    n1, n2 = f"4169_DE-LU_hour_{W1}.json", f"4169_DE-LU_hour_{W2}.json"
    d = {n1: woche(W1, 168), n2: woche(W2, 72)}
    neu, ers, gleich, letzter = abruf.abruf(tmp_path, bis="2026-11-12", von="2026-11-02", holen=fake(d), jetzt=jetzt)
    assert (neu, ers, gleich) == (2, 0, 0)
    assert str(letzter) == "2026-11-11"                       # 72 Stunden ab Montag = bis Mittwoch 23 Uhr
    m = pd.read_csv(tmp_path / "manifest.csv")
    assert (m["sha256"] == [hashlib.sha256(d[n]).hexdigest() for n in (n1, n2)]).all()
    # zweiter Lauf: nichts Neues
    assert abruf.abruf(tmp_path, bis="2026-11-12", von="2026-11-02", holen=fake(d), jetzt=jetzt)[:3] == (0, 0, 2)
    # SMARD ergänzt Woche 2 nachträglich: alte Zeile „ersetzt“, neue Datei unter eigenem Namen
    d[n2] = woche(W2, 168)
    neu, ers, gleich, _ = abruf.abruf(tmp_path, bis="2026-11-16", von="2026-11-02", holen=fake(d),
                                      jetzt=datetime(2026, 11, 17, 8, tzinfo=timezone.utc))
    assert (neu, ers, gleich) == (0, 1, 1)
    m = pd.read_csv(tmp_path / "manifest.csv")
    assert list(m["status"]) == ["aktiv", "ersetzt", "aktiv"]
    assert (tmp_path / n2).read_bytes() == woche(W2, 72)       # nichts überschrieben
    # 01_daten liest genau die aktiven Dateien und prüft deren Prüfsummen
    roh, gelesen, gesamt = daten.lade_roh(tmp_path)
    assert (gelesen, gesamt) == (2, 3) and len(roh) == 336
