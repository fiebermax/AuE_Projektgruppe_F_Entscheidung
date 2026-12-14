"""Schritt 1: SMARD-Rohdaten prüfen und zu einer Stundentabelle zusammenführen.

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Eingabe:  data/raw/*.json + data/raw/manifest.csv (unverändert, mit SHA-256)
Ausgabe:  data/processed/preise.csv   eine Zeile je UTC-Stunde
          ergebnisse/datenpruefung.md  Prüfprotokoll (Schritt, Regel, vorher, nachher, betroffen)
Prinzip:  Nichts wird gelöscht, aufgefüllt oder gekappt, ohne dass es im Protokoll steht.
          Ein Verstoß gegen eine Prüfregel bricht den Lauf ab (kein stilles Weiterrechnen).
"""
import csv
import hashlib
import json

import pandas as pd

from gemeinsam import ROOT, TZ, de, params, pfad


class DatenFehler(RuntimeError):
    pass


def lade_roh(raw_dir):
    manifest = list(csv.DictReader(open(raw_dir / "manifest.csv", encoding="utf-8")))
    zeilen, dateien = [], 0
    for m in manifest:
        if m.get("status", "aktiv") != "aktiv":
            continue
        datei = raw_dir / m["datei"]
        inhalt = datei.read_bytes()
        if hashlib.sha256(inhalt).hexdigest() != m["sha256"]:
            raise DatenFehler(f"SHA-256 weicht ab: {m['datei']}")
        dateien += 1
        for ts_ms, preis in json.loads(inhalt)["series"]:
            if preis is not None:
                zeilen.append((ts_ms, float(preis)))
    df = pd.DataFrame(zeilen, columns=["ts_ms", "preis_eur_mwh"])
    df["ts_utc"] = pd.to_datetime(df["ts_ms"], unit="ms", utc=True)
    return df.drop(columns="ts_ms"), dateien, len(manifest)


def bereinige(df, p):
    log = []
    n0 = len(df)
    # Dubletten: gleiche Stunde aus überlappenden Wochendateien
    doppelt = df.duplicated("ts_utc", keep=False)
    widerspruch = df[doppelt].groupby("ts_utc")["preis_eur_mwh"].nunique()
    if (widerspruch > 1).any():
        raise DatenFehler(f"{int((widerspruch > 1).sum())} Stunden mit widersprüchlichen Preisen")
    df = df.drop_duplicates("ts_utc").sort_values("ts_utc").reset_index(drop=True)
    log.append(("Dubletten", "gleiche UTC-Stunde, gleicher Preis: eine bleibt; anderer Preis: Abbruch", n0, len(df), n0 - len(df)))

    # Zeitraum nach lokalem Kalenderdatum
    df["ts_lokal"] = df["ts_utc"].dt.tz_convert(TZ)
    df["datum"] = df["ts_lokal"].dt.date
    von = pd.Timestamp(p["zeitraeume"]["daten_von"]).date()
    bis = pd.Timestamp(p["zeitraeume"]["daten_bis"]).date()
    n1 = len(df)
    df = df[(df["datum"] >= von) & (df["datum"] <= bis)].reset_index(drop=True)
    log.append(("Zeitraum", f"lokales Datum {von} bis {bis}", n1, len(df), n1 - len(df)))

    # Vollständigkeit: lückenloses UTC-Stundenraster
    raster = pd.date_range(df["ts_utc"].min(), df["ts_utc"].max(), freq="h")
    fehlend = raster.difference(df["ts_utc"])
    if len(fehlend):
        raise DatenFehler(f"{len(fehlend)} fehlende Stunden, erste: {fehlend[0]}")
    log.append(("Vollständigkeit", "lückenloses UTC-Stundenraster, nichts aufgefüllt", len(df), len(df), 0))

    # Plausibilität: SDAC-Preisgrenzen
    m = p["markt"]
    aussen = ~df["preis_eur_mwh"].between(m["preis_min"], m["preis_max"])
    if aussen.any():
        raise DatenFehler(f"{int(aussen.sum())} Preise außerhalb {m['preis_min']}..{m['preis_max']}")
    log.append(("Plausibilität", f"{m['preis_min']} ≤ Preis ≤ {m['preis_max']} €/MWh", len(df), len(df), 0))

    df["stunde"] = df["ts_lokal"].dt.hour
    return df[["ts_utc", "ts_lokal", "datum", "stunde", "preis_eur_mwh"]], log


def main():
    p = params()
    roh, dateien, manifest_n = lade_roh(ROOT / "data" / "raw")
    df, log = bereinige(roh, p)
    df.to_csv(pfad("data", "processed", "preise.csv"), index=False)
    with open(pfad("ergebnisse", "datenpruefung.md"), "w", encoding="utf-8") as f:
        f.write(f"# Datenprüfung\n\nQuelle: {p['markt']['quelle']}\n\n")
        f.write(f"Rohdateien geprüft (SHA-256 = Manifest): {dateien} von {manifest_n}\n\n")
        f.write("| Schritt | Regel | vorher | nachher | betroffen |\n|---|---|---|---|---|\n")
        for s in log:
            f.write("| " + " | ".join(str(x) for x in s) + " |\n")
        f.write(f"\nErgebnis: {len(df)} Stunden, {df['datum'].min()} bis {df['datum'].max()}, "
                f"Preis min {de(df['preis_eur_mwh'].min(), 2)} / max {de(df['preis_eur_mwh'].max(), 2)} €/MWh\n")
    print(f"01_daten: {len(df)} Stunden geschrieben")


if __name__ == "__main__":
    main()
