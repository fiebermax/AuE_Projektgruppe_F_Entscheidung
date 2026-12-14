"""Schritt 11 (K7): Steuerung nach der Einführung – Kennzahl, Schwellen, Nachsteuern, am Datensatz getestet.

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Kennzahl:   modellierte Ersparnis der Woche = Kosten(22 Uhr) − Kosten(gewählte Stunde), Strom + Personal, aus den
            Day-Ahead-Preisen × 8 MWh berechnet. Sie misst den Markt, nicht die Umsetzung; ob die Reinigung wirklich
            um 3 Uhr lief, meldet die Schichtleitung (Abweichungen), die Menge prüft eine Lastgangmessung im Pilot.
Glättung:   gleitendes Mittel über 8 Wochen (eine Woche allein schwankt zu stark, Schritt 7: ρ ≈ 0,5).
Warnung:    gleitendes Mittel unter dem 5-%-Quantil des Trainings (2023–24) → Energieeinkauf prüft die Ursache.
Rücknahme:  gleitendes Mittel unter 0 € → die Maßnahme kostet Geld → zurück zu 22 Uhr, Entscheidung Werkleitung.
Nachsteuern: jedes Quartal die im letzten Jahr beste Startstunde bestimmen; wechseln nur, wenn sie mehr als
            2.000 € pro Jahr besser ist (gegen Hin-und-her durch Zufall).
Test:       rückwirkend 2022 bis 10/2026 (Fehlalarme), getrennt für die Testwochen 2025–10/2026, die die Schwelle
            nicht gesehen hat (außerhalb der Stichprobe), und in Szenarien ab 2025, in denen das Nachttal flacher wird
            oder sich umkehrt (Erkennungszeit, vermiedener Verlust). Sensitivität: Fenster 4/8/13 Wochen ×
            Quantil 2,5/5/10 %.
Ausgabe:    ergebnisse/steuerung.md, ergebnisse/grafiken/16_kennzahl_verlauf.png, 17_schwellen_szenarien.png
"""
import importlib

import matplotlib
import matplotlib.dates as mdates
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gemeinsam import de, params, pct, pfad  # noqa: E402

n04 = importlib.import_module("04_aktionen")
SZENARIO_START = pd.Timestamp("2025-01-06")
SZENARIEN = {"wie gemessen": 1.0, "Tal halb so tief": 0.5, "Tal verschwindet": 0.0, "Tal kehrt sich um": -0.5}


def wochenkennzahl():
    """Strom- und Personalanteil der Wochenersparnis a1 ggü. a0, alle vollständigen Wochen inkl. 2022."""
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"), parse_dates=["woche"])
    k = aw.pivot_table(index="woche", columns="aktion", values=["strom_eur", "personal_eur"])
    d = pd.DataFrame({"strom": k["strom_eur"]["a0"] - k["strom_eur"]["a1"],
                      "personal": k["personal_eur"]["a0"] - k["personal_eur"]["a1"]})
    d["periode"] = aw[aw["aktion"] == "a0"].set_index("woche")["periode"].reindex(d.index)
    return d.sort_index()


def regeln_anwenden(ersparnis, warn, ruecknahme, fenster):
    gl = ersparnis.rolling(fenster).mean()
    return gl, gl < warn, gl < ruecknahme


def erste(maske, ab):
    t = maske[(maske.index >= ab) & maske]
    return t.index[0] if len(t) else None


def nachsteuern(p, schwelle):
    """Quartalsweise beste Stunde der letzten 52 Wochen; Wechsel nur bei > WECHSEL_SCHWELLE € pro Jahr Vorteil."""
    n = pd.read_csv(pfad("data", "processed", "naechte.csv"), parse_dates=["nacht", "start_utc"])
    n["gesamt"] = n["kosten_eur"] + n04.personalkosten(n["start_utc"], p)
    tab = n.pivot_table(index="nacht", columns="start_h", values="gesamt")
    aktuell = n04.fester_start(n, p)
    protokoll = []
    for stichtag in pd.date_range("2025-01-01", "2026-10-01", freq="QS"):
        hist = tab[(tab.index < stichtag) & (tab.index >= stichtag - pd.Timedelta(days=364))]
        jahr = hist.mean() * 365
        beste = int(jahr.idxmin())
        vorteil = jahr[aktuell] - jahr[beste]
        wechsel = beste != aktuell and vorteil > schwelle
        protokoll.append({"stichtag": stichtag.date(), "aktuell": aktuell, "beste": beste,
                          "vorteil_eur_jahr": vorteil, "wechsel": wechsel})
        if wechsel:
            aktuell = beste
    return pd.DataFrame(protokoll)


def warnschwelle(d, st):
    tr = d[d["periode"] == "training"]
    return float(tr["ersparnis"].rolling(st["fenster_wochen"]).mean().quantile(st["warn_quantil"]))


def main():
    p = params()
    st = p["steuerung"]
    FENSTER, WECHSEL_SCHWELLE, RUECK = st["fenster_wochen"], st["wechsel_schwelle_eur_jahr"], st["ruecknahme_eur_woche"]
    d = wochenkennzahl()
    d["ersparnis"] = d["strom"] + d["personal"]
    warn = warnschwelle(d, st)
    gl, w_mask, r_mask = regeln_anwenden(d["ersparnis"], warn, RUECK, FENSTER)
    real = d["periode"].isin(["training", "test"])
    warnungen_real = int((w_mask & real).sum())
    ruecknahmen_real = int((r_mask & real).sum())
    warnungen_2022 = int((w_mask & (d["periode"] == "stresstest")).sum())
    test = d["periode"] == "test"
    warnungen_test, ruecknahmen_test = int((w_mask & test).sum()), int((r_mask & test).sum())

    # Sensitivität der frei gewählten Parameter Fenster und Quantil (alles außerhalb der Stichprobe gezählt)
    sens = []
    for fen in (4, 8, 13):
        for qu in (0.025, 0.05, 0.10):
            wv = warnschwelle(d, {"fenster_wochen": fen, "warn_quantil": qu})
            _, wm_, rm_ = regeln_anwenden(d["ersparnis"], wv, RUECK, fen)
            e_um = d["strom"].where(d.index < SZENARIO_START, d["strom"] * SZENARIEN["Tal kehrt sich um"]) + d["personal"]
            _, wmu, rmu = regeln_anwenden(e_um, wv, RUECK, fen)
            tr_ = erste(rmu, SZENARIO_START)
            sens.append({"fenster": fen, "quantil": qu, "warn": wv, "warn_test": int((wm_ & test).sum()),
                         "rueck_test": int((rm_ & test).sum()),
                         "wochen_bis_ruecknahme_umkehr": None if tr_ is None else int((tr_ - SZENARIO_START).days // 7)})
    sens = pd.DataFrame(sens)

    # Szenarien: ab SZENARIO_START wird der Stromvorteil mit f skaliert (Nachttal flacher / umgekehrt)
    sz = []
    verlauf = {}
    for name, f in SZENARIEN.items():
        e = d["strom"].where(d.index < SZENARIO_START, d["strom"] * f) + d["personal"]
        g, wm, rm = regeln_anwenden(e, warn, RUECK, FENSTER)
        verlauf[name] = g
        tw, trk = erste(wm, SZENARIO_START), erste(rm, SZENARIO_START)
        nach = d.index >= SZENARIO_START
        verlust_ohne = max(0.0, float(-e[nach & (e < 0)].sum()))                    # Verlustwochen, wenn nie zurückgenommen
        if trk is not None:
            verlust_mit = max(0.0, float(-e[nach & (d.index <= trk) & (e < 0)].sum()))
        else:
            verlust_mit = verlust_ohne
        sz.append({"szenario": name, "faktor": f,
                   "wochen_bis_warnung": None if tw is None else int((tw - SZENARIO_START).days // 7),
                   "wochen_bis_ruecknahme": None if trk is None else int((trk - SZENARIO_START).days // 7),
                   "ersparnis_eur_jahr_danach": float(e[nach].mean() * 52),
                   "verlust_ohne_regel": verlust_ohne, "verlust_mit_regel": verlust_mit})
    sz = pd.DataFrame(sz)
    ns = nachsteuern(p, WECHSEL_SCHWELLE)

    # ---------- Bericht ----------
    with open(pfad("ergebnisse", "steuerung.md"), "w", encoding="utf-8") as f:
        f.write("# Steuerung (K7): Kennzahl, Schwellen, Nachsteuern – am Datensatz getestet\n\n")
        f.write("## Wer entscheidet was anders als bisher (Vorschlag, mit dem Praxispartner abzustimmen)\n\n"
                "| Rolle | bisher | neu |\n|---|---|---|\n"
                "| Werkleitung | Reinigung um 22 Uhr, keine Kennzahl | beschließt Einführung, Pilot und Rücknahme |\n"
                "| Energieeinkauf | Day-Ahead nachts ohne Bezug zur Reinigung | liest jeden Montag den Wochenbericht, "
                "klärt Warnungen, schlägt Nachsteuern vor |\n"
                "| Schichtleitung Reinigung | plant 22–24 Uhr | plant fest 3–5 Uhr, meldet Abweichungen |\n"
                "| Betriebsrat | – | stimmt der Verlegung zu (Nachtarbeit, Freitag → Samstagmorgen) |\n\n")
        f.write(f"## Kennzahl und Schwellen\n\n"
                f"- **Kennzahl:** modellierte Ersparnis je Woche ggü. 22 Uhr (Strom + Personal, Day-Ahead-Preise × 8 MWh), "
                f"gleitend über {FENSTER} Wochen. Sie misst den Markt, nicht die Umsetzung: Ob wirklich um 3 Uhr gereinigt "
                "wurde, meldet die Schichtleitung; die tatsächliche Menge misst der Lastgang im Pilot.\n"
                f"- **Warnschwelle:** {de(warn)} € je Woche (5-%-Quantil der gleitenden Mittel im Training 2023–24). "
                "Folge: Energieeinkauf prüft die Ursache und berichtet der Werkleitung.\n"
                f"- **Rücknahmeschwelle:** {de(RUECK)} € je Woche. Darunter kostet die Verlegung Geld; die Werkleitung entscheidet "
                "über die Rückkehr zu 22 Uhr.\n"
                f"- **Nachsteuern:** jedes Quartal beste Stunde der letzten 52 Wochen; Wechsel nur bei mehr als "
                f"{de(WECHSEL_SCHWELLE)} € pro Jahr Vorteil.\n\n")
        f.write("## Rückwirkender Test der Schwellen\n\n"
                f"| Zeitraum | Wochen | Warnungen | Rücknahmen |\n|---|---|---|---|\n"
                f"| 2023 bis 10/2026 (Training + Test) | {int(real.sum())} | {warnungen_real} | {ruecknahmen_real} |\n"
                f"| davon nur Test 2025–10/2026 (Schwelle nicht gesehen) | {int(test.sum())} | {warnungen_test} | "
                f"{ruecknahmen_test} |\n"
                f"| 2022 (Krise) | {int((d['periode'] == 'stresstest').sum())} | {warnungen_2022} | "
                f"{int((r_mask & (d['periode'] == 'stresstest')).sum())} |\n\n")
        f.write(f"Die Rücknahmeschwelle hätte in keinem echten Zeitraum ausgelöst"
                if ruecknahmen_real == 0 else "**Die Rücknahmeschwelle hätte im echten Zeitraum ausgelöst**")
        f.write(f". Warnungen gab es in {warnungen_real} von {int(real.sum())} Wochen "
                f"({pct(warnungen_real / real.sum(), 1)}); sie fallen in flache Phasen, in denen die Verlegung wenig "
                "bringt, aber nichts kostet. Außerhalb der Stichprobe (nur Testwochen, die die Schwelle nicht gesehen hat) "
                f"waren es {warnungen_test} Warnungen und {ruecknahmen_test} Rücknahmen in {int(test.sum())} Wochen.\n\n"
                "### Sensitivität der frei gewählten Parameter (Testwochen und Umkehr-Szenario)\n\n"
                "| Fenster (Wochen) | Quantil | Warnschwelle € je Woche | Warnungen im Test | Rücknahmen im Test | "
                "Wochen bis Rücknahme bei Umkehr |\n|---|---|---|---|---|---|\n")
        for _, r in sens.iterrows():
            f.write(f"| {int(r['fenster'])} | {pct(r['quantil'], 1)} | {de(r['warn'])} | {int(r['warn_test'])} | "
                    f"{int(r['rueck_test'])} | {'–' if pd.isna(r['wochen_bis_ruecknahme_umkehr']) else int(r['wochen_bis_ruecknahme_umkehr'])} |\n")
        f.write(f"\nKeine Kombination löst im Test eine Rücknahme aus "
                if int(sens["rueck_test"].sum()) == 0 else "\n**Mindestens eine Kombination löst im Test eine Rücknahme aus** ")
        f.write(f"(Summe {int(sens['rueck_test'].sum())}). Ein kürzeres Fenster erkennt eine Umkehr schneller "
                f"({'–' if sens['wochen_bis_ruecknahme_umkehr'].isna().all() else int(sens['wochen_bis_ruecknahme_umkehr'].min())} statt "
                f"{'–' if sens['wochen_bis_ruecknahme_umkehr'].isna().all() else int(sens['wochen_bis_ruecknahme_umkehr'].max())} Wochen); "
                "ein höheres Quantil warnt öfter. 8 Wochen und 5 % liegen jeweils in der Mitte und bleiben gesetzt.\n\n")
        f.write(f"## Szenarien ab {SZENARIO_START.date()}: Was, wenn das Nachttal flacher wird oder sich umkehrt?\n\n"
                "| Szenario | Faktor Stromvorteil | Wochen bis Warnung | Wochen bis Rücknahme | Ersparnis danach "
                "€ pro Jahr | Verlust ohne Regel € | Verlust mit Regel € |\n|---|---|---|---|---|---|---|\n")
        for _, r in sz.iterrows():
            fw = "–" if pd.isna(r["wochen_bis_warnung"]) else str(int(r["wochen_bis_warnung"]))
            fr = "–" if pd.isna(r["wochen_bis_ruecknahme"]) else str(int(r["wochen_bis_ruecknahme"]))
            f.write(f"| {r['szenario']} | {de(r['faktor'], 1)} | {fw} | {fr} | {de(r['ersparnis_eur_jahr_danach'])} | "
                    f"{de(r['verlust_ohne_regel'])} | {de(r['verlust_mit_regel'])} |\n")
        um = sz[sz["szenario"] == "Tal kehrt sich um"].iloc[0]
        f.write("\n**Lesart:** „wie gemessen“ zeigt die echten Daten ab 2025 (Warnungen in flachen Phasen, keine "
                "Rücknahme). ")
        for _, r in sz.iloc[1:].iterrows():
            teile = [f"Bei „{r['szenario']}“"]
            teile.append("warnt die Regel nach " + (f"{int(r['wochen_bis_warnung'])} Wochen" if not
                         pd.isna(r["wochen_bis_warnung"]) else "keiner Woche"))
            teile.append("und nimmt " + (f"nach {int(r['wochen_bis_ruecknahme'])} Wochen zurück" if not
                         pd.isna(r["wochen_bis_ruecknahme"]) else "nicht zurück"))
            f.write(" ".join(teile) + ". ")
        f.write(f"Verschwindet die Ersparnis, ist die Rücknahme richtig: Ohne Vorteil gibt es keinen Grund für "
                f"eine Schicht um 3 Uhr. Kehrt sich das Tal um, begrenzt die Regel den Verlust bis 10/2026 auf "
                f"{de(um['verlust_mit_regel'])} € statt {de(um['verlust_ohne_regel'])} €.\n\n")
        lo, hi = st["satz_angestellte_eur_h"]
        einr = [st["bericht_einrichtung_h"] * x for x in (lo, hi)]
        lesen = [st["bericht_lesen_min_woche"] / 60 * 52 * x for x in (lo, hi)]
        manuell = [st["manuell_h_woche"] * 52 * x for x in (lo, hi)]
        f.write("## Nutzen und Aufwand des automatischen Wochenberichts (`src/12_wochenbericht.py`)\n\n"
                "| Posten | Annahme (params.yaml) | € |\n|---|---|---|\n"
                f"| Einrichtung einmalig | {de(st['bericht_einrichtung_h'])} h × {lo}–{hi} €/h | {de(einr[0])}–{de(einr[1])} |\n"
                f"| Lesen pro Jahr | {de(st['bericht_lesen_min_woche'])} Min. je Woche | {de(lesen[0])}–{de(lesen[1])} |\n"
                f"| Alternative: von Hand rechnen pro Jahr | {de(st['manuell_h_woche'], 1)} h je Woche | "
                f"{de(manuell[0])}–{de(manuell[1])} |\n"
                f"| Schutz bei umgekehrtem Nachttal (Szenario oben) | gemessen | "
                f"{de(um['verlust_ohne_regel'] - um['verlust_mit_regel'])} vermiedener Verlust |\n\n"
                "Ohne Kennzahl sieht niemand, ob die Verlegung noch spart: Die Stromrechnung trennt die Reinigung nicht "
                "von der übrigen Nachtlast (Nachtlast unbekannt, Auskunft Partner). Der Bericht kostet im ersten Jahr "
                f"höchstens {de(einr[1] + lesen[1])} € und spart gegenüber dem Rechnen von Hand mindestens "
                f"{de(manuell[0] - einr[1] - lesen[1])} €.\n\n")
        f.write("## Nachsteuern der festen Uhrzeit (rückwirkend 2025 bis 10/2026)\n\n"
                "| Stichtag | aktuelle Stunde | beste Stunde der letzten 52 Wochen | Vorteil € pro Jahr | Wechsel |\n"
                "|---|---|---|---|---|\n")
        for _, r in ns.iterrows():
            f.write(f"| {r['stichtag']} | {r['aktuell']} Uhr | {r['beste']} Uhr | {de(r['vorteil_eur_jahr'])} | "
                    f"{'ja' if r['wechsel'] else 'nein'} |\n")
        f.write(f"\nIn {len(ns)} Quartalsprüfungen {'gab es keinen' if not ns['wechsel'].any() else 'gab es einen'} "
                "Wechsel. Die Regel hält 3 Uhr, solange keine andere Stunde klar besser ist.\n")

    # ---------- Grafik 16: Kennzahl im Verlauf ----------
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(d.index, d["ersparnis"], width=5, color="#257de0", alpha=0.35, label="Ersparnis der Woche")
    ax.plot(gl.index, gl, color="#257de0", lw=2, label=f"gleitendes Mittel {FENSTER} Wochen")
    ax.axhline(warn, color="#f2a600", lw=1.5, ls="--")
    ax.text(d.index[2], warn, f"Warnschwelle {de(warn)} €", va="bottom", fontsize=8.5, color="#191919")
    ax.axhline(0, color="#ec4647", lw=1.5)
    ax.text(d.index[2], 0, "Rücknahmeschwelle 0 €", va="bottom", fontsize=8.5, color="#191919")
    ax.axvspan(d.index[0], pd.Timestamp("2022-12-31"), color="#9c9c9c", alpha=0.12)
    ax.text(pd.Timestamp("2022-06-01"), ax.get_ylim()[1] * 0.92, "2022 (Krise)", fontsize=8.5, ha="center")
    ax.set_ylabel("€ je Woche ggü. 22 Uhr")
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v)))
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    ax.set_title(f"Rückwirkend getestet: {warnungen_real} Warnungen, {ruecknahmen_real} Rücknahmen in "
                 f"{int(real.sum())} Wochen 2023–10/2026", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "16_kennzahl_verlauf.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 17: Szenarien ----------
    fig, ax = plt.subplots(figsize=(10, 4))
    farben = {"wie gemessen": "#257de0", "Tal halb so tief": "#00b894", "Tal verschwindet": "#f2a600",
              "Tal kehrt sich um": "#ec4647"}
    ab = pd.Timestamp("2024-07-01")
    for name, g in verlauf.items():
        g = g[g.index >= ab]
        ax.plot(g.index, g, color=farben[name], lw=2)
        ax.text(g.index[-1] + pd.Timedelta(days=10), g.iloc[-1], name, fontsize=8.5, va="center")
        r = sz[sz["szenario"] == name].iloc[0]
        if not pd.isna(r["wochen_bis_ruecknahme"]):
            t = SZENARIO_START + pd.Timedelta(weeks=int(r["wochen_bis_ruecknahme"]))
            ax.plot(t, g.loc[t], "X", ms=10, color=farben[name], mec="white")
    ax.axhline(warn, color="#f2a600", lw=1, ls="--")
    ax.axhline(0, color="#ec4647", lw=1)
    ax.axvline(SZENARIO_START, color="#191919", lw=1, ls=":")
    ax.text(SZENARIO_START + pd.Timedelta(days=7), ax.get_ylim()[1] * 0.9, "Szenario beginnt", fontsize=8.5)
    ax.set_xlim(ab, d.index[-1] + pd.Timedelta(days=150))
    ax.set_ylabel(f"gleitendes Mittel {FENSTER} Wochen, €")
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    um = sz[sz["szenario"] == "Tal kehrt sich um"].iloc[0]
    ax.set_title(f"Kehrt sich das Nachttal um, nimmt die Regel nach {int(um['wochen_bis_ruecknahme'])} Wochen zurück "
                 "(X = Rücknahme;\ndanach zeigt die Linie, was ohne Regel passiert wäre)", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "17_schwellen_szenarien.png"), dpi=150)
    plt.close(fig)
    sz.to_csv(pfad("ergebnisse", "steuerung_szenarien.csv"), index=False)
    ns.to_csv(pfad("ergebnisse", "steuerung_nachsteuern.csv"), index=False)
    print(open(pfad("ergebnisse", "steuerung.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
