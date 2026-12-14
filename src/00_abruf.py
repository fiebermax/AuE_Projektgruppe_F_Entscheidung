"""Schritt 0 (optional): Neue SMARD-Wochendateien abrufen und mit SHA-256 ins Manifest eintragen.

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Aufruf:  python3 00_abruf.py              holt alle Wochen ab der letzten Woche im Manifest bis heute
         python3 00_abruf.py --bis 2026-11-30
Danach:  in params.yaml `zeitraeume.daten_bis` (und ggf. `test`) auf das ausgegebene Datum setzen, dann `make all`.

Regeln:  Vorhandene Dateien werden nie überschrieben. Hat SMARD eine Woche nachträglich ergänzt (andere Prüfsumme),
         wird die neue Fassung unter eigenem Namen gespeichert und die alte Zeile im Manifest auf „ersetzt“ gesetzt.
         So bleibt jeder Stand nachvollziehbar, und 01_daten.py liest nur Zeilen mit Status „aktiv“.
Quelle:  Bundesnetzagentur | SMARD.de, Lizenz CC BY 4.0.
"""
import argparse
import csv
import hashlib
import json
import urllib.request
from datetime import datetime, timezone

import pandas as pd

from gemeinsam import ROOT, TZ

BASIS = "https://www.smard.de/app/chart_data"
FILTER, REGION, AUFL = "4169", "DE-LU", "hour"
SPALTEN = ["datei", "quelle", "filter", "region", "aufloesung", "woche_start_utc_ms", "woche_start_berlin", "url",
           "abgerufen_am_utc", "smard_created_utc", "bytes", "sha256", "status"]


def holen_http(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=30) as r:          # noqa: S310 (feste https-Adresse)
        return r.read()


def lies_manifest(raw_dir):
    pfad = raw_dir / "manifest.csv"
    if not pfad.exists():
        return []
    return list(csv.DictReader(open(pfad, encoding="utf-8")))


def schreib_manifest(raw_dir, zeilen):
    with open(raw_dir / "manifest.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN)
        w.writeheader()
        w.writerows(zeilen)


def abruf(raw_dir, bis=None, von=None, holen=holen_http, jetzt=None):
    """Lädt fehlende oder geänderte Wochen; gibt (neu, ersetzt, unverändert, letzter_voller_tag) zurück."""
    jetzt = jetzt or datetime.now(timezone.utc)
    manifest = lies_manifest(raw_dir)
    aktiv = {m["woche_start_utc_ms"]: m for m in manifest if m["status"] == "aktiv"}
    if von is None:
        von = (pd.Timestamp(int(max(aktiv, key=int)), unit="ms", tz="UTC") if aktiv
               else pd.Timestamp("2022-01-01", tz=TZ))
    von = pd.Timestamp(von).tz_localize(TZ) if pd.Timestamp(von).tzinfo is None else pd.Timestamp(von)
    bis = pd.Timestamp(bis or jetzt.date()).tz_localize(TZ) + pd.Timedelta(days=1)
    index = json.loads(holen(f"{BASIS}/{FILTER}/{REGION}/index_{AUFL}.json"))["timestamps"]
    gewaehlt = [t for t in index if von - pd.Timedelta(days=7) <= pd.Timestamp(t, unit="ms", tz="UTC") < bis]
    neu = ersetzt = gleich = 0
    letzter = None
    for ts in gewaehlt:
        name = f"{FILTER}_{REGION}_{AUFL}_{ts}.json"
        url = f"{BASIS}/{FILTER}/{REGION}/{name}"
        inhalt = holen(url)
        daten = json.loads(inhalt)
        sha = hashlib.sha256(inhalt).hexdigest()
        werte = [s for s in daten["series"] if s[1] is not None]
        if werte:
            ende = pd.Timestamp(werte[-1][0], unit="ms", tz="UTC").tz_convert(TZ)
            voll = (ende + pd.Timedelta(hours=1)).normalize() - pd.Timedelta(days=1)   # letzter Tag mit Stunde 23
            letzter = voll if letzter is None else max(letzter, voll)
        alt = aktiv.get(str(ts))
        if alt is not None and alt["sha256"] == sha:
            gleich += 1
            continue
        if alt is not None:
            alt["status"] = "ersetzt"
            name = name.replace(".json", f"__abruf{jetzt:%Y%m%d%H%M}.json")
            ersetzt += 1
        else:
            neu += 1
        (raw_dir / name).write_bytes(inhalt)
        created = daten.get("meta_data", {}).get("created")
        manifest.append({
            "datei": name, "quelle": "SMARD", "filter": FILTER, "region": REGION, "aufloesung": AUFL,
            "woche_start_utc_ms": str(ts),
            "woche_start_berlin": str(pd.Timestamp(ts, unit="ms", tz="UTC").tz_convert(TZ).date()),
            "url": url, "abgerufen_am_utc": f"{jetzt:%Y-%m-%dT%H:%M:%SZ}",
            "smard_created_utc": (pd.Timestamp(created, unit="ms", tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
                                  if created else ""),
            "bytes": str(len(inhalt)), "sha256": sha, "status": "aktiv"})
        aktiv[str(ts)] = manifest[-1]
    schreib_manifest(raw_dir, manifest)
    return neu, ersetzt, gleich, (letzter.date() if letzter is not None else None)


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--bis", help="letztes Datum (lokal), Standard heute")
    a.add_argument("--von", help="erstes Datum (lokal), Standard letzte Woche im Manifest")
    arg = a.parse_args()
    neu, ersetzt, gleich, letzter = abruf(ROOT / "data" / "raw", bis=arg.bis, von=arg.von)
    print(f"00_abruf: {neu} neue, {ersetzt} ersetzte, {gleich} unveränderte Wochendateien")
    if letzter:
        print(f"Letzter vollständiger Tag: {letzter} → in params.yaml zeitraeume.daten_bis setzen, dann make all")


if __name__ == "__main__":
    main()
