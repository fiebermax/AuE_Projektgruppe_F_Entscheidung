"""Schritt 14 (Skript 310 Teil D/F): Mehrere Ziele und Risikohaltung.

Paketverantwortung (Prüfung und Entscheidung): R4 Carolin Krema. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

A. Kriterien je Aktion aus den Daten: Ersparnis (Bayes, € pro Jahr), Hygiene-Puffer bis 06 Uhr (h, schlechteste
   Nacht), Nachtbelastung (Arbeitsstunden 0–5 Uhr je Nacht), Planbarkeit (Anteil Nächte mit gleicher Startzeit wie
   die Vornacht), Planungsaufwand (h pro Jahr). Training + Test.
B. Mindestanforderung Hygiene: Puffer ≥ mindestpuffer_h in jeder Nacht. Wer sie verletzt, wird zusätzlich als
   Variante „nur Starts bis 3 Uhr“ neu gerechnet (faire Chance statt bloßem Ausschluss).
C. AHP (Eigenvektor, CR ≤ 0,1) gegen einfaches Scoring (direkte Gewichte); Werte linear auf 0–1 (schlechteste–beste
   Aktion). Kipppunkt: Gewicht der Ersparnis, ab dem a1 vor a0 liegt (übrige Gewichte im AHP-Verhältnis).
   Der Hygiene-Puffer ist nur Mindestanforderung (B), kein gewichtetes Kriterium; seine Korrelation mit der
   Nachtbelastung wird ausgewiesen, die frühere Fassung mit Puffer als Kriterium läuft als Sensitivität mit.
D. Nutzenfunktion u(x) = (1 − e^(−(x − x_min)/ρ)) / (1 − e^(−(x_max − x_min)/ρ)) über die Ergebnismatrix:
   Ändert Risikoscheu (kleines ρ) die Wahl? Kipppunkt ρ*. Halbierungsmethode: aus dem Sicherheitsäquivalent der
   50/50-Lotterie zwischen x_min und x_max folgt ρ (Fragebogen für den Entscheider in ergebnisse/ziele.md).
Ausgabe: ergebnisse/ziele.md, grafiken/21_kriterien.png, 22_ahp_kipppunkt.png, 23_nutzen_risiko.png,
ergebnisse/ziele_beitraege.csv (AHP-Beitrag je Kriterium und Aktion)
"""
import importlib

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import brentq  # noqa: E402

from gemeinsam import de, params, pct, pfad  # noqa: E402

n04 = importlib.import_module("04_aktionen")
n05 = importlib.import_module("05_matrix")
AKT = ["a0", "a1", "a2", "a3"]
NAME = {"a0": "a0 22 Uhr", "a1": "a1 fest 3 Uhr", "a2": "a2 wöchentlich", "a3": "a3 täglich",
        "a2'": "a2' wöchentlich, Start ≤ 3 Uhr", "a3'": "a3' täglich, Start ≤ 3 Uhr"}
FARBE = {"a0": "#9c9c9c", "a1": "#257de0", "a2": "#f47230", "a3": "#00b894", "a2'": "#f47230", "a3'": "#00b894"}
ENDE = {22: 24, 23: 25, 0: 26, 1: 27, 2: 28, 3: 29, 4: 30}           # Blockende in Stunden ab Mitternacht Vortag
RI = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32}       # Saaty, Zufallsindex


def ahp(m):
    m = np.asarray(m, float)
    werte, vek = np.linalg.eig(m)
    i = int(np.argmax(werte.real))
    w = np.abs(vek[:, i].real)
    w = w / w.sum()
    lam = float(werte[i].real)
    n = len(m)
    ci = (lam - n) / (n - 1)
    return w, lam, ci, (ci / RI[n] if RI[n] else 0.0)


def nutzen(x, lo, hi, rho):
    if rho is None or np.isinf(rho):
        return (x - lo) / (hi - lo)
    return (1 - np.exp(-(x - lo) / rho)) / (1 - np.exp(-(hi - lo) / rho))


def rho_aus_sicherheitsaequivalent(se, lo, hi):
    """Halbierungsmethode: u(SE) = 0,5 für die 50/50-Lotterie (lo, hi) → ρ. SE in der Mitte = risikoneutral."""
    mitte = (lo + hi) / 2
    if abs(se - mitte) < 1e-9:
        return np.inf
    f = lambda r: nutzen(se, lo, hi, r) - 0.5                  # noqa: E731
    return brentq(f, 1e-3 * (hi - lo), 1e4 * (hi - lo)) if se < mitte else -brentq(
        lambda r: nutzen(se, lo, hi, -r) - 0.5, 1e-3 * (hi - lo), 1e4 * (hi - lo))


def kriterien(an, z, ersparnis, planung):
    an = an.merge(z, on="woche")
    an = an[an["periode"].isin(["training", "test"])]
    zeilen = {}
    for a, g in an.groupby("aktion"):
        g = g.sort_values("nacht")
        puffer = 30 - g["start_h"].map(ENDE)
        tief = g["start_h"].map(lambda h: sum(((h + k) % 24) < 5 for k in range(2)))
        zeilen[a] = {"Ersparnis": ersparnis[a], "Hygiene-Puffer": float(puffer.min()),
                     "Puffer unter Minimum (Anteil Nächte)": None, "Nachtbelastung": float(tief.mean()),
                     "Planbarkeit": float((g["start_h"].diff().iloc[1:] == 0).mean()),
                     "Planungsaufwand": planung.get(a, 0.0), "_puffer": puffer}
    return zeilen


def main():
    p = params()
    zp = p["ziele"]
    rng_k = zp["kriterien"]
    an = pd.read_csv(pfad("data", "processed", "aktionen_naechte.csv"), parse_dates=["nacht", "woche"])
    wo = pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"])[["woche", "periode", "zustand"]]
    reg = pd.read_csv(pfad("ergebnisse", "regeln.csv"), index_col=0)["Bayes (Erwartungswert)"]
    planung = {"a2": zp["a2_planung_h_jahr"], "a3": zp["a3_planung_h_jahr"],
               "a2'": zp["a2_planung_h_jahr"], "a3'": zp["a3_planung_h_jahr"]}
    k = kriterien(an, wo, reg.to_dict(), planung)
    for a in k:
        k[a]["Puffer unter Minimum (Anteil Nächte)"] = float((k[a]["_puffer"] < zp["mindestpuffer_h"]).mean())

    # B: Varianten mit Startverbot nach 3 Uhr neu rechnen
    n = pd.read_csv(pfad("data", "processed", "naechte.csv"), parse_dates=["nacht", "start_utc"])
    letzte = max(h for h, e in ENDE.items() if 30 - e >= zp["mindestpuffer_h"] and h < 12)
    n_r = n[(n["start_h"] >= 22) | (n["start_h"] <= letzte)]
    an_r, aw_r, _ = n04.aktionen(n_r, pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"]), p)
    e_r, pj_r, _ = n05.matrix(aw_r, ["training", "test"])
    ew_r = e_r.mul(pj_r, axis=1).sum(axis=1)
    an_r = an_r.rename(columns={})
    an_r["aktion"] = an_r["aktion"].map({"a2": "a2'", "a3": "a3'"})
    k_r = kriterien(an_r.dropna(subset=["aktion"]), wo, {"a2'": ew_r["a2"], "a3'": ew_r["a3"]}, planung)
    for a in k_r:
        k_r[a]["Puffer unter Minimum (Anteil Nächte)"] = float((k_r[a]["_puffer"] < zp["mindestpuffer_h"]).mean())
    k.update(k_r)
    tab = pd.DataFrame({a: {c: v for c, v in d.items() if not c.startswith("_")} for a, d in k.items()}).T
    tab = tab.loc[["a0", "a1", "a2", "a3", "a2'", "a3'"]]
    zulaessig = [a for a in tab.index if tab.loc[a, "Puffer unter Minimum (Anteil Nächte)"] == 0]

    # C: AHP und Scoring über die zulässigen Aktionen
    w_ahp, lam, ci, cr = ahp(zp["ahp"])
    w_sc = np.array(zp["scoring_gewichte"], float)
    w_sc = w_sc / w_sc.sum()
    richtung = {"Ersparnis": 1, "Hygiene-Puffer": 1, "Nachtbelastung": -1, "Planbarkeit": 1, "Planungsaufwand": -1}
    werte = tab.loc[zulaessig, rng_k].astype(float)
    norm = pd.DataFrame(index=werte.index, columns=rng_k, dtype=float)
    for c in rng_k:
        lo, hi = werte[c].min(), werte[c].max()
        norm[c] = 0.5 if hi == lo else ((werte[c] - lo) / (hi - lo) if richtung[c] > 0 else (hi - werte[c]) / (hi - lo))
    s_ahp = norm.mul(w_ahp, axis=1).sum(axis=1)
    s_sc = norm.mul(w_sc, axis=1).sum(axis=1)
    # Kipppunkt Gewicht Ersparnis (übrige im AHP-Verhältnis)
    rest = w_ahp[1:] / w_ahp[1:].sum()
    gitter = np.linspace(0, 1, 1001)
    kurven = {a: np.array([g * norm.loc[a, rng_k[0]] + (1 - g) * (norm.loc[a, rng_k[1:]] * rest).sum()
                           for g in gitter]) for a in norm.index}
    diff = kurven["a1"] - kurven["a0"]
    w_stern = float(gitter[np.argmax(diff > 0)]) if (diff > 0).any() else None

    # Doppelzählung prüfen: Puffer und Nachtbelastung je Nacht hängen beide an der Startzeit
    alle = pd.concat([an, an_r.dropna(subset=["aktion"])])
    alle = alle[alle["nacht"] >= "2023-01-01"]
    puf = 30 - alle["start_h"].map(ENDE)
    tie = alle["start_h"].map(lambda h: sum(((h + kk) % 24) < 5 for kk in range(2)))
    r_puffer_nacht = float(np.corrcoef(puf, tie)[0, 1])
    # Sensitivität: frühere Fassung mit Hygiene-Puffer als gewichtetem Kriterium
    k5 = zp["kriterien_mit_puffer"]
    w5, _, _, cr5 = ahp(zp["ahp_mit_puffer"])
    werte5 = tab.loc[zulaessig, k5].astype(float)
    norm5 = pd.DataFrame(index=werte5.index, columns=k5, dtype=float)
    for c in k5:
        lo5, hi5 = werte5[c].min(), werte5[c].max()
        norm5[c] = 0.5 if hi5 == lo5 else ((werte5[c] - lo5) / (hi5 - lo5) if richtung[c] > 0 else (hi5 - werte5[c]) / (hi5 - lo5))
    s5 = norm5.mul(w5, axis=1).sum(axis=1)
    rest5 = w5[1:] / w5[1:].sum()
    d5 = np.array([g * (norm5.loc["a1", k5[0]] - norm5.loc["a0", k5[0]])
                   + (1 - g) * ((norm5.loc["a1", k5[1:]] - norm5.loc["a0", k5[1:]]) * rest5).sum() for g in gitter])
    w_stern5 = float(gitter[np.argmax(d5 > 0)]) if (d5 > 0).any() else None

    # Geldsicht: Ersparnis je Person und Tiefnachtstunde; Hygiene-Puffer 2 h → feste Stunde 2 Uhr
    personen = p["personal"]["personen"]
    tief_a1 = float(tab.loc["a1", "Nachtbelastung"])
    je_nacht = reg["a1"] / 365
    je_person_h = je_nacht / (personen * tief_a1)
    zulage = zp["tiefnacht_zulage_eur_h"] * personen * tief_a1 * 365
    q2 = {**p, "aktionen": {**p["aktionen"], "a1_fest_start_h": 2}}
    _, aw2, _ = n04.aktionen(n, pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"]), q2)
    e2, pj2, _ = n05.matrix(aw2, ["training", "test"])
    ew_2uhr = float(e2.mul(pj2, axis=1).sum(axis=1)["a1"])

    # D: Nutzenfunktion über die Ergebnismatrix
    e = pd.read_csv(pfad("ergebnisse", "matrix.csv"), index_col=0)
    pz = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)["p"]
    lo, hi = float(e.values.min()), float(e.values.max())
    rhos = [2000, 5000, 10000, 20000, 50000, 100000, np.inf]
    eu = pd.DataFrame({r: {a: float((nutzen(e.loc[a], lo, hi, r) * pz).sum()) for a in AKT} for r in rhos}).T
    fein = np.geomspace(500, 1e6, 400)
    d12 = np.array([float((nutzen(e.loc["a1"], lo, hi, r) * pz).sum() - (nutzen(e.loc["a2"], lo, hi, r) * pz).sum())
                    for r in fein])
    rho_stern = float(fein[np.argmax(d12 > 0)]) if (d12 > 0).any() and (d12 < 0).any() else None

    with open(pfad("ergebnisse", "ziele.md"), "w", encoding="utf-8") as f:
        f.write("# Mehrere Ziele und Risikohaltung (Skript 310 Teil D/F)\n\n## A. Kriterien aus den Daten "
                "(Training + Test)\n\n| Aktion | Ersparnis € pro Jahr | Hygiene-Puffer bis 06 Uhr, schlechteste Nacht (h) | "
                f"Nächte unter {zp['mindestpuffer_h']} h Puffer | Nachtbelastung (h zwischen 0 und 5 Uhr je Nacht) | "
                "Planbarkeit (gleiche Startzeit wie Vornacht) | Planungsaufwand h pro Jahr |\n|---|---|---|---|---|---|---|\n")
        for a, r in tab.iterrows():
            f.write(f"| {NAME[a]} | {de(r['Ersparnis'])} | {de(r['Hygiene-Puffer'])} | "
                    f"{pct(r['Puffer unter Minimum (Anteil Nächte)'], 1)} | {de(r['Nachtbelastung'], 2)} | "
                    f"{pct(r['Planbarkeit'], 1)} | {de(r['Planungsaufwand'])} |\n")
        f.write(f"\n## B. Mindestanforderung Hygiene\n\nZulässig ist nur, was in jeder Nacht mindestens "
                f"{zp['mindestpuffer_h']} h vor Produktionsstart fertig ist. a2 und a3 verletzen das in "
                f"{pct(tab.loc['a2', 'Puffer unter Minimum (Anteil Nächte)'], 1)} bzw. "
                f"{pct(tab.loc['a3', 'Puffer unter Minimum (Anteil Nächte)'], 1)} der Nächte (Start 4 Uhr). Darum sind sie "
                f"zusätzlich mit Startverbot nach {letzte} Uhr gerechnet (a2', a3'): Ersparnis {de(ew_r['a2'])} bzw. "
                f"{de(ew_r['a3'])} € pro Jahr (ohne Startverbot {de(reg['a2'])} bzw. {de(reg['a3'])} €). Die Auflage kostet "
                f"a2 also {de(max(reg['a2'] - ew_r['a2'], 0))} € pro Jahr: Die späten Starts bringen a2 über Training und Test nichts. "
                f"Zulässig und verglichen: {', '.join(NAME[a] for a in zulaessig)}.\n\n")
        f.write(f"## C. AHP gegen einfaches Scoring\n\n**Kriterien:** {', '.join(rng_k)}. Der Hygiene-Puffer ist "
                f"Mindestanforderung (Abschnitt B) und wird nicht zusätzlich gewichtet. Er hinge an derselben Startzeit wie "
                f"die Nachtbelastung (Korrelation je Nacht r = {de(r_puffer_nacht, 2)}) und zählte sonst doppelt.\n\n"
                f"Paarvergleich (Teamvorschlag, ein Konsensurteil je Paar, daher keine Aggregation nötig): λ_max = "
                f"{de(lam, 3)}, CI = {de(ci, 3)}, **CR = {de(cr, 3)}** "
                + ("(≤ 0,1, konsistent)" if cr <= 0.1 else "(**> 0,1, inkonsistent – Paarvergleich überarbeiten**)")
                + ".\n\n| Kriterium | AHP-Gewicht | Scoring-Gewicht |\n|---|---|---|\n")
        for c, a_, s_ in zip(rng_k, w_ahp, w_sc):
            f.write(f"| {c} | {pct(a_, 1)} | {pct(s_, 1)} |\n")
        f.write("\n| Aktion | AHP-Nutzwert | Rang | Scoring-Nutzwert | Rang |\n|---|---|---|---|---|\n")
        ra, rs = s_ahp.rank(ascending=False).astype(int), s_sc.rank(ascending=False).astype(int)
        for a in s_ahp.sort_values(ascending=False).index:
            f.write(f"| {NAME[a]} | {de(s_ahp[a], 3)} | {ra[a]} | {de(s_sc[a], 3)} | {rs[a]} |\n")
        f.write(f"\nMit dem AHP-Vorschlag liegt a1 {'vor' if s_ahp['a1'] > s_ahp['a0'] else 'hinter'} a0 "
                f"({de(s_ahp['a1'], 3)} zu {de(s_ahp['a0'], 3)}), beim einfachen Scoring "
                + ("gleichauf" if abs(s_sc['a1'] - s_sc['a0']) < 0.005 else
                   ("vorn" if s_sc['a1'] > s_sc['a0'] else "dahinter"))
                + f" ({de(s_sc['a1'], 3)} zu {de(s_sc['a0'], 3)}). "
                + (f"**Kipppunkt:** a1 liegt vor a0, sobald die Ersparnis mindestens {pct(w_stern, 1)} des Gewichts "
                   f"bekommt (AHP-Vorschlag: {pct(w_ahp[0], 1)}, Abstand {de(100 * (w_ahp[0] - w_stern), 1)} Prozentpunkte). "
                   "Zwischen a1 und a0 entscheidet allein, ob die Ersparnis schwerer wiegt als die Nachtbelastung; "
                   "Planbarkeit und Aufwand sind bei beiden gleich. " if w_stern is not None else "")
                + "Die Werte sind linear zwischen schlechtester und bester zulässiger Aktion skaliert; kommt eine Aktion "
                "hinzu, ändern sich die Skalen (bekannte Schwäche, Rangumkehr), darum steht der Kipppunkt dabei.\n\n"
                f"**Sensitivität (frühere Fassung mit Hygiene-Puffer als fünftem Kriterium, CR = {de(cr5, 3)}):** a1 "
                f"{de(s5['a1'], 3)} gegen a0 {de(s5['a0'], 3)}; Kipppunkt {pct(w_stern5, 1) if w_stern5 is not None else '–'} bei "
                f"{pct(w5[0], 1)} Gewicht. Die Doppelzählung hatte den Abstand künstlich auf "
                f"{de(100 * (w5[0] - w_stern5), 1) if w_stern5 is not None else '–'} Prozentpunkte verengt.\n\n")
        f.write("**Dieselbe Abwägung in Euro:** Die Verlegung bringt "
                f"{de(je_nacht)} € je Nacht, also {de(je_person_h, 1)} € je Person und Stunde Arbeit zwischen 0 und 5 Uhr "
                f"({personen} Personen × {de(tief_a1, 0)} h). Eine Tiefnachtzulage von {de(zp['tiefnacht_zulage_eur_h'])} € "
                f"je Stunde (Diskussionsvorschlag) kostet {de(zulage)} € pro Jahr; es blieben {de(reg['a1'] - zulage)} €. "
                "So wird die Belastung bezahlt ausgeglichen statt nur gewichtet (FMEA Rang 1).\n\n"
                f"**Falls der Partner 2 h Puffer verlangt:** Dann ist die feste Stunde 2 Uhr (Ende 4 Uhr). Sie spart "
                f"{de(ew_2uhr)} € pro Jahr, {pct(ew_2uhr / reg['a1'] - 1, 1)} gegenüber 3 Uhr. Die Empfehlung bleibt, "
                "nur die Uhrzeit rückt eine Stunde vor.\n\n")
        f.write("## D. Nutzenfunktion und Risikohaltung\n\nExponentielle Nutzenfunktion über die Ergebnismatrix "
                f"(x_min = {de(lo)} €, x_max = {de(hi)} €). ρ ist die Risikotoleranz: klein = risikoscheu, ∞ = risikoneutral "
                "(dann gleich Bayes).\n\n| ρ € | " + " | ".join(NAME[a] for a in AKT) + " | a1 − a2 | Wahl |\n|---|---|---|---|---|---|---|\n")
        for r, z in eu.iterrows():
            wahl = "a1 ≈ a2" if abs(z["a1"] - z["a2"]) < 0.005 else NAME[z.idxmax()]
            f.write(f"| {'∞' if np.isinf(r) else de(r)} | " + " | ".join(de(z[a], 3) for a in AKT)
                    + f" | {de(round(z['a1'] - z['a2'], 4) + 0.0, 4)} | {wahl} |\n")
        f.write(f"\n{'Kipppunkt: Unterhalb ρ* ≈ ' + de(rho_stern) + ' € liegt a2 vorn, darüber a1, aber nie um mehr als ' + de(abs(eu['a1'] - eu['a2']).max(), 3) + ' Nutzenpunkte (Spalte a1 − a2). ' if rho_stern else ''}"
                "a0 und a3 liegen bei jeder Risikohaltung hinten. Risikoscheu verschiebt also höchstens die Wahl "
                "zwischen den gleichwertigen a1 und a2, und dort entscheidet der Aufwand (Schritt 13).\n\n")
        f.write("### Halbierungsmethode: Fragebogen für den Entscheider\n\n"
                f"1. „Sie erhalten mit je 50 % {de(max(lo, 0))} € oder {de(hi)} € Ersparnis pro Jahr. Welcher sichere Betrag "
                "wäre Ihnen gleich lieb?“ → Sicherheitsäquivalent SE₁ (u = 0,5).\n"
                "2. „50/50 zwischen x_min und SE₁?“ → SE₂ (u = 0,25). 3. „50/50 zwischen SE₁ und x_max?“ → SE₃ (u = 0,75).\n"
                "4. Aus SE₁ folgt ρ (`rho_aus_sicherheitsaequivalent` in `src/14_ziele.py`); SE₂ und SE₃ prüfen, ob die "
                "exponentielle Form passt. Beispiel: SE₁ = 40.000 € ergibt ρ = "
                f"{de(rho_aus_sicherheitsaequivalent(40000, lo, hi))} €.\n\n"
                "Einsatz: Die Werksleitung beantwortet die drei Fragen in der Beschlusssitzung vor dem Pilotstart. Bis dahin "
                "zeigt Tabelle D, dass die Wahl bei keiner Risikotoleranz zwischen a0/a3 und a1/a2 kippt; die Antworten "
                "können nur die Wahl zwischen den gleichwertigen a1 und a2 verschieben.\n")

    # ---------- Grafik 21: Kriterien ----------
    zeig = ["a0", "a1", "a2'", "a3'"]
    fig, axes = plt.subplots(1, len(rng_k), figsize=(2.5 * len(rng_k), 3.6))
    for ax, c in zip(axes, rng_k):
        v = tab.loc[zeig, c].astype(float)
        ax.bar(range(len(zeig)), v / (1000 if c == "Ersparnis" else 1), color=[FARBE[a] for a in zeig], width=0.65)
        ax.set_xticks(range(len(zeig)), [a for a in zeig], fontsize=9)
        einheit = {"Ersparnis": "T€/Jahr", "Hygiene-Puffer": "h (schlechteste Nacht)", "Nachtbelastung": "h je Nacht 0–5 Uhr",
                   "Planbarkeit": "Anteil gleiche Startzeit", "Planungsaufwand": "h pro Jahr"}[c]
        pfeil = "↑ besser" if richtung[c] > 0 else "↓ besser"
        ax.set_title(f"{c}\n{einheit}, {pfeil}", fontsize=9, loc="left")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
            lambda v, _: de(v, 0) if abs(v - round(v)) < 1e-9 else de(v, 1)))
    fig.suptitle("Kein Kandidat ist überall vorn: 3 Uhr spart am meisten, 22 Uhr schont Hygiene-Puffer und Nachtruhe "
                 "(a2', a3' = nur Starts bis 3 Uhr)", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "21_kriterien.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 22: AHP-Kipppunkt ----------
    fig, ax = plt.subplots(figsize=(8.5, 4))
    enden = {}
    for a in norm.index:
        ax.plot(gitter, kurven[a], color=FARBE[a], lw=2, ls="--" if "'" in a else "-")
        enden.setdefault(round(float(kurven[a][-1]), 2), []).append(a)
    for y_, gruppe in enden.items():
        ax.text(1.02, y_, " und ".join(gruppe) if len(gruppe) > 1 else NAME[gruppe[0]], fontsize=8.5, va="center")
    ax.axvline(w_ahp[0], color="#191919", lw=1, ls=":")
    ax.text(w_ahp[0] + 0.01, 0.9, f"AHP-Vorschlag {pct(w_ahp[0])}", fontsize=8.5, va="top")
    if w_stern is not None:
        ax.axvline(w_stern, color="#ec4647", lw=1)
        ax.text(w_stern + 0.01, 0.05, f"Kipppunkt {pct(w_stern)}", fontsize=8.5, color="#191919")
    ax.set_xlim(0, 1.3)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylim(0, 1.04)
    ax.set_xlabel("Gewicht der Ersparnis (übrige Kriterien im AHP-Verhältnis)")
    ax.set_ylabel("Nutzwert (0–1)")
    ax.grid(color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: pct(v) if v <= 1 else ""))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 1)))
    ax.set_title(f"3 Uhr gewinnt ab {pct(w_stern)} Gewicht für die Ersparnis; der AHP-Vorschlag gibt ihr {pct(w_ahp[0])}"
                 if w_stern is not None else "Nutzwert nach Gewicht der Ersparnis", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "22_ahp_kipppunkt.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 23: Risikohaltung ----------
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    enden = {}
    for a in AKT:
        y = [float((nutzen(e.loc[a], lo, hi, r) * pz).sum()) for r in fein]
        ax.plot(fein, y, color=FARBE[a], lw=2, ls="--" if a == "a2" else "-")
        enden.setdefault(round(y[-1], 2), []).append(a)
    for y_, gruppe in enden.items():
        ax.text(fein[-1] * 1.15, y_, " und ".join(gruppe) + " (deckungsgleich)" if len(gruppe) > 1 else NAME[gruppe[0]],
                fontsize=8.5, va="center")
    ax.set_xscale("log")
    ax.set_xlim(fein[0], fein[-1] * 8)
    ax.set_xlabel("Risikotoleranz ρ in € (log; links risikoscheu, rechts risikoneutral)")
    ax.set_ylabel("Erwartungsnutzen")
    ax.grid(color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v) if v <= fein[-1] else ""))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 1)))
    ax.set_title("Bei jeder Risikohaltung liegen a1 und a2 gleichauf vorn, a0 und a3 dahinter", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "23_nutzen_risiko.png"), dpi=150)
    plt.close(fig)
    tab.drop(columns=[], errors="ignore").to_csv(pfad("ergebnisse", "ziele_kriterien.csv"))
    pd.DataFrame({"ahp": w_ahp, "scoring": w_sc}, index=rng_k).to_csv(pfad("ergebnisse", "ziele_gewichte.csv"))
    norm.mul(w_ahp, axis=1).to_csv(pfad("ergebnisse", "ziele_beitraege.csv"))   # AHP-Beitrag je Kriterium (Folie 10)
    print(open(pfad("ergebnisse", "ziele.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
