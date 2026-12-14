"""Schritt 2: Je Nacht die Stromkosten jedes möglichen 2-h-Reinigungsblocks und das Merkmal Nachtspreizung.

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Nacht d = lokale Zeit d 22:00 bis d+1 06:00 (Abend des Datums d). Gerechnet wird entlang der UTC-Stunden,
damit Zeitumstellungsnächte (7 oder 9 Stunden) korrekt sind: Kein Preis fehlt, keiner zählt doppelt.
Kosten eines Blocks = Leistung (MW) × Σ Preise der Blockstunden (je 1 h) × Spot-Anteil nachts.

Ausgabe: data/processed/naechte.csv  eine Zeile je Nacht und Startstunde (lokal)
         data/processed/nacht_merkmale.csv  eine Zeile je Nacht: Kosten Status quo, Minimum, Spreizung
"""
import pandas as pd

from gemeinsam import TZ, params, pfad


def naechte(preise: pd.DataFrame, p: dict) -> pd.DataFrame:
    r = p["reinigung"]
    mw, dauer, faktor = r["leistung_mw"], r["dauer_h"], r["spot_anteil_nacht"]
    df = preise.sort_values("ts_utc").reset_index(drop=True)
    lok = df["ts_utc"].dt.tz_convert(TZ)
    # Nachtdatum: 22/23 Uhr gehören zur Nacht desselben Datums, 0–5 Uhr zur Nacht des Vortags
    h = lok.dt.hour
    in_fenster = (h >= r["fenster_start_h"]) | (h < r["fenster_ende_h"])
    # Kalenderrechnung auf dem Datum, nicht auf der Uhrzeit: „minus 24 h“ wäre in Umstellungsnächten falsch
    nachtdatum = (pd.to_datetime(lok.dt.date) - pd.to_timedelta((h < r["fenster_ende_h"]).astype(int), unit="D")).dt.date
    df = df.assign(stunde=h, nacht=nachtdatum)[in_fenster.values]

    zeilen = []
    for nacht, g in df.groupby("nacht", sort=True):
        g = g.reset_index(drop=True)
        # nur vollständige Nächte: erste Stunde 22 Uhr, letzte Stunde 5 Uhr
        if g["stunde"].iloc[0] != r["fenster_start_h"] or g["stunde"].iloc[-1] != r["fenster_ende_h"] - 1:
            continue
        for i in range(len(g) - dauer + 1):
            block = g.iloc[i:i + dauer]
            zeilen.append({
                "nacht": nacht,
                "start_h": int(block["stunde"].iloc[0]),
                "start_utc": block["ts_utc"].iloc[0],
                "kosten_eur": round(mw * block["preis_eur_mwh"].sum() * faktor, 4),
                "preis_mittel": block["preis_eur_mwh"].mean(),
                "stunden_nacht": len(g),
            })
    out = pd.DataFrame(zeilen)
    # In der Oktober-Umstellungsnacht gibt es zwei Blöcke, die um „2 Uhr“ starten: den günstigeren behalten
    # wäre Zukunftswissen. Wir behalten den ersten (zeitlich früheren) Start, wie ihn ein Schichtplan meint.
    out = out.drop_duplicates(["nacht", "start_h"], keep="first")
    return out


def merkmale(n: pd.DataFrame, p: dict) -> pd.DataFrame:
    sq = p["reinigung"]["status_quo_start_h"]
    mwh = p["reinigung"]["leistung_mw"] * p["reinigung"]["dauer_h"]
    a = n[n["start_h"] == sq].set_index("nacht")["kosten_eur"].rename("kosten_status_quo")
    m = n.groupby("nacht")["kosten_eur"].min().rename("kosten_min")
    beste = n.loc[n.groupby("nacht")["kosten_eur"].idxmin()].set_index("nacht")["start_h"].rename("bester_start_h")
    out = pd.concat([a, m, beste], axis=1).reset_index()
    # Nachtspreizung in €/MWh: wie viel teurer der Status quo je MWh ist als der beste Block derselben Nacht
    out["spreizung_eur_mwh"] = (out["kosten_status_quo"] - out["kosten_min"]) / mwh
    return out


def main():
    p = params()
    preise = pd.read_csv(pfad("data", "processed", "preise.csv"), parse_dates=["ts_utc"])
    n = naechte(preise, p)
    n.to_csv(pfad("data", "processed", "naechte.csv"), index=False)
    m = merkmale(n, p)
    m.to_csv(pfad("data", "processed", "nacht_merkmale.csv"), index=False)
    print(f"02_naechte: {m['nacht'].nunique()} vollständige Nächte, {len(n)} Blöcke")


if __name__ == "__main__":
    main()
