"""Schritt 4: Die vier Aktionen je Nacht und Woche durchrechnen (Strom, Personal, Bereitschaft).

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber; Mitwirkung R3 Susan Jaturat (Kosten je Aktion als Eingang der Matrix). Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

a0 Unterlassen: 22–24 Uhr (Status quo)
a1 Feste Uhrzeit: der im Training 2023–24 im Mittel günstigste Block, danach unverändert
a2 Wochenplanung: Freitag 08:00 je Wochentag der Folgewoche der Start mit den geringsten mittleren Kosten
   der letzten n gleichen Wochentage, deren Preise dann bekannt sind (Nächte bis einschließlich Donnerstag)
a3 Tagesplanung: täglich nach der Day-Ahead-Auktion (ca. 12:45) der günstigste Block der kommenden Nacht;
   dafür Rufbereitschaft des Reinigungsteams 22–06 Uhr
Ausgabe: data/processed/aktionen_naechte.csv, data/processed/aktionen_wochen.csv
"""
from datetime import date, timedelta

import numpy as np
import pandas as pd

from gemeinsam import TZ, params, pfad

AKTIONEN = ["a0", "a1", "a2", "a3"]


def ostersonntag(j):
    a, b, c = j % 19, j // 100, j % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741
    m = (a + 11 * h + 22 * l) // 451
    monat = (h + l - 7 * m + 114) // 31
    tag = ((h + l - 7 * m + 114) % 31) + 1
    return date(j, monat, tag)


def feiertage_bayern(jahre, mariae=False):
    fs = set()
    for j in jahre:
        o = ostersonntag(j)
        fs |= {date(j, 1, 1), date(j, 1, 6), o - timedelta(2), o + timedelta(1), date(j, 5, 1),
               o + timedelta(39), o + timedelta(50), o + timedelta(60), date(j, 10, 3), date(j, 11, 1),
               date(j, 12, 25), date(j, 12, 26)}
        if mariae:
            fs.add(date(j, 8, 15))
    return fs


def personalkosten(start_utc: pd.Series, p: dict) -> pd.Series:
    """Personalkosten eines 2-h-Blocks: je Stunde der höchste Zuschlag des Kalendertags dieser Stunde."""
    q, dauer = p["personal"], p["reinigung"]["dauer_h"]
    ft = feiertage_bayern(range(2021, 2028), q["mariae_himmelfahrt"])
    summe = pd.Series(0.0, index=start_utc.index)
    for k in range(dauer):
        lok = (start_utc + pd.Timedelta(hours=k)).dt.tz_convert(TZ)
        z = np.full(len(lok), q["zuschlag_nacht"])                     # alle Reinigungsstunden liegen 22–06 Uhr
        z = np.where(lok.dt.weekday >= 5, np.maximum(z, q["zuschlag_wochenende"]), z)
        z = np.where(lok.dt.date.isin(ft), np.maximum(z, q["zuschlag_feiertag"]), z)
        summe += q["personen"] * q["stundensatz_eur"] * (1 + z)
    return summe


def fester_start(n: pd.DataFrame, p: dict) -> int:
    if p["aktionen"]["a1_fest_start_h"] is not None:
        return int(p["aktionen"]["a1_fest_start_h"])
    von, bis = (pd.Timestamp(x) for x in p["zeitraeume"]["training"])
    tr = n[(n["nacht"] >= von) & (n["nacht"] <= bis)]
    return int(tr.groupby("start_h")["kosten_eur"].mean().idxmin())


def wochenplan(n: pd.DataFrame, fenster: int, ersatz: int) -> pd.Series:
    """Start je Nacht für a2, nur mit Wissen bis Freitag 08:00 vor der Planwoche."""
    kosten = n.pivot_table(index="nacht", columns="start_h", values="kosten_eur")
    naechte = kosten.index
    plan = {}
    for nacht in naechte:
        montag = nacht - pd.Timedelta(days=nacht.weekday())
        stichtag = montag - pd.Timedelta(days=4)                      # Donnerstag: letzte bekannte Nacht
        hist = kosten[(kosten.index <= stichtag) & (kosten.index.weekday == nacht.weekday())].tail(fenster)
        if len(hist) < fenster:
            continue
        wahl = int(hist.mean().idxmin())
        plan[nacht] = wahl if not np.isnan(kosten.loc[nacht, wahl]) else ersatz
    return pd.Series(plan, name="start_h")


def main():
    p = params()
    n = pd.read_csv(pfad("data", "processed", "naechte.csv"), parse_dates=["nacht", "start_utc"])
    w = pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"])
    an, aw, fest = aktionen(n, w, p)
    an.to_csv(pfad("data", "processed", "aktionen_naechte.csv"), index=False)
    aw.to_csv(pfad("data", "processed", "aktionen_wochen.csv"), index=False)
    print(f"04_aktionen: feste Uhrzeit a1 = {fest} Uhr (Training), {aw['woche'].nunique()} Wochen")


def aktionen(n: pd.DataFrame, w: pd.DataFrame, p: dict):
    """Alle vier Aktionen je Nacht und Woche; n braucht nacht, start_h, start_utc, kosten_eur (personal_eur optional)."""
    n = n.copy()
    if "personal_eur" not in n:
        n["personal_eur"] = personalkosten(n["start_utc"], p)
    sq, fest = p["reinigung"]["status_quo_start_h"], fester_start(n, p)
    idx = n.set_index(["nacht", "start_h"])

    a2 = wochenplan(n, p["aktionen"]["a2_fenster_wochen"], fest)
    a3 = n.loc[n.groupby("nacht")["kosten_eur"].idxmin()].set_index("nacht")["start_h"]
    starts = pd.DataFrame({"a0": sq, "a1": fest, "a2": a2, "a3": a3}, index=a3.index).dropna().astype(int)
    # Fehlt die geplante Stunde in einer Nacht (Zeitumstellung im März: es gibt kein „2 Uhr“), beginnt die
    # Reinigung zur nächsten vorhandenen Stunde derselben Nacht (2 Uhr wird zu 3 Uhr, wie die Uhr springt).
    vorhanden = n.groupby("nacht")["start_h"].apply(set)
    folge = [22, 23, 0, 1, 2, 3, 4, 5]
    for a in ("a0", "a1", "a2"):
        for nacht in starts.index:
            h = starts.at[nacht, a]
            if h not in vorhanden[nacht]:
                starts.at[nacht, a] = next(x for x in folge[folge.index(h):] if x in vorhanden[nacht])

    zeilen = []
    for nacht, s in starts.iterrows():
        for a in AKTIONEN:
            r = idx.loc[(nacht, s[a])]
            zeilen.append({"nacht": nacht, "aktion": a, "start_h": s[a],
                           "strom_eur": r["kosten_eur"], "personal_eur": r["personal_eur"]})
    an = pd.DataFrame(zeilen)
    q = p["personal"]
    bereitschaft = (q["personen"] * q["stundensatz_eur"] * p["aktionen"]["a3_bereitschaft_anteil"]
                    * p["aktionen"]["a3_bereitschaft_stunden"])
    an["bereitschaft_eur"] = np.where(an["aktion"] == "a3", bereitschaft, 0.0)
    an["gesamt_eur"] = an["strom_eur"] + an["personal_eur"] + an["bereitschaft_eur"]

    an["woche"] = an["nacht"] - pd.to_timedelta(an["nacht"].dt.weekday, unit="D")
    aw = an.groupby(["woche", "aktion"])[["strom_eur", "personal_eur", "bereitschaft_eur", "gesamt_eur"]].sum()
    aw["naechte"] = an.groupby(["woche", "aktion"]).size()
    aw = aw.reset_index()
    aw = aw[aw["naechte"] == 7].merge(w[["woche", "periode", "zustand"]], on="woche")
    # nur Wochen, in denen alle vier Aktionen vollständig gerechnet sind
    voll = aw.groupby("woche")["aktion"].nunique() == len(AKTIONEN)
    aw = aw[aw["woche"].isin(voll[voll].index)]
    basis = aw[aw["aktion"] == "a0"].set_index("woche")["gesamt_eur"]
    aw["ersparnis_eur"] = basis.reindex(aw["woche"]).values - aw["gesamt_eur"].values
    return an, aw, fest


if __name__ == "__main__":
    main()
