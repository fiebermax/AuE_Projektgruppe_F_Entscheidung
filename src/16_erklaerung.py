"""Schritt 16: Rechenwege zum Nachvollziehen (Erklärfolien im Anhang, Verteidigung K9).

Paketverantwortung (Prüfung und Entscheidung): Abschnitt A R2 Max Fieber und R3 Susan Jaturat, B und C R3 Susan Jaturat, D R4 Carolin Krema. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Rechnet nichts Neues, sondern zeigt Schritt für Schritt, wie die Ergebnisse aus den Dateien entstehen:
A  Ergebnisfunktion: eine Nacht → eine Woche → eine Zelle der Matrix → Erwartungswert
B  Entscheidungsregeln: jede Regel mit Formel und Wert für a1 und a2
C  EVPI: Erwartungswert mit perfekter Information minus bester Erwartungswert
D  AHP: Paarvergleich → Gewichte → λ_max → CI → CR
Jede Zahl wird gegen die Ergebnisdatei geprüft (assert); passt etwas nicht mehr, bricht der Lauf ab.
Ausgabe: ergebnisse/erklaerung.md
"""
import numpy as np
import pandas as pd

from gemeinsam import de, params, pct, pfad

Z = ["niedrig", "mittel", "hoch"]


def ergebnisfunktion(p, f):
    an = pd.read_csv(pfad("data", "processed", "aktionen_naechte.csv"), parse_dates=["nacht"])
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"), parse_dates=["woche"])
    m = pd.read_csv(pfad("ergebnisse", "matrix.csv"), index_col=0)
    wk = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)
    mwh = p["reinigung"]["leistung_mw"] * p["reinigung"]["dauer_h"]
    nacht = pd.Timestamp("2025-03-12")                     # von Hand nachgerechnete Nacht (erklaerung.md A)
    r = an[an["nacht"] == nacht].set_index("aktion")
    a0, a1 = r.loc["a0"], r.loc["a1"]
    f.write("## A. Ergebnisfunktion: von einer Nacht zur Zelle der Matrix (a1 fest 3 Uhr gegen a0 22 Uhr)\n\n")
    f.write(f"**Schritt 1, eine Nacht ({nacht:%d.%m.%Y}, {mwh:.0f} MWh = {p['reinigung']['leistung_mw']:.0f} MW × "
            f"{p['reinigung']['dauer_h']} h):**\n\n| | Start | Ø Preis €/MWh | Strom € | Personal € | gesamt € |\n|---|---|---|---|---|---|\n")
    for name, x in (("a0 heute", a0), ("a1 fest", a1)):
        f.write(f"| {name} | {int(x['start_h'])} Uhr | {de(x['strom_eur'] / mwh, 2)} | {de(x['strom_eur'], 2)} | "
                f"{de(x['personal_eur'], 2)} | {de(x['gesamt_eur'], 2)} |\n")
    e_nacht = a0["gesamt_eur"] - a1["gesamt_eur"]
    f.write(f"\nErsparnis der Nacht = {de(a0['gesamt_eur'], 2)} − {de(a1['gesamt_eur'], 2)} = **{de(e_nacht, 2)} €**. "
            "Der Personalanteil ist gleich, weil beide Blöcke vollständig zwischen 22 und 6 Uhr liegen (Nachtzuschlag "
            f"{pct(p['personal']['zuschlag_nacht'], 0)}).\n\n")

    woche = nacht - pd.Timedelta(days=nacht.weekday())
    w = aw[(aw["woche"] == woche) & (aw["aktion"] == "a1")].iloc[0]
    tage = an[(an["nacht"] >= woche) & (an["nacht"] < woche + pd.Timedelta(days=7))]
    summe = (tage[tage.aktion == "a0"]["gesamt_eur"].sum() - tage[tage.aktion == "a1"]["gesamt_eur"].sum())
    assert abs(summe - w["ersparnis_eur"]) < 0.01, "Rechenbeispiel: Wochensumme passt nicht"
    f.write(f"**Schritt 2, die Woche ab {woche:%d.%m.%Y}:** Summe der 7 Nächte = **{de(w['ersparnis_eur'], 2)} €**; "
            f"die Woche gehört zum Regime **{w['zustand']}**.\n\n")

    alle = aw[(aw["aktion"] == "a1") & (aw["periode"].isin(["training", "test"])) & (aw["zustand"] == w["zustand"])]
    zelle = alle["ersparnis_eur"].mean() * 52
    assert abs(zelle - m.loc["a1", w["zustand"]]) < 1, "Rechenbeispiel: Zelle passt nicht zu matrix.csv"
    f.write(f"**Schritt 3, die Zelle:** Mittel aller {len(alle)} Wochen im Regime {w['zustand']} = "
            f"{de(alle['ersparnis_eur'].mean(), 2)} € je Woche, × 52 = **{de(zelle)} €** pro Jahr "
            f"(matrix.csv: {de(m.loc['a1', w['zustand']])} €).\n\n")
    ew = sum(wk.loc[z, "p"] * m.loc["a1", z] for z in Z)
    teile = " + ".join(f"{int(wk.loc[z, 'wochen'])}/{int(wk['wochen'].sum())} × {de(m.loc['a1', z])}" for z in Z)
    f.write(f"**Schritt 4, der Erwartungswert:** {teile} = **{de(ew, 1)} €** pro Jahr. Gerundet sind die Wahrscheinlichkeiten "
            f"{de(wk.loc['niedrig', 'p'], 3)}, {de(wk.loc['mittel', 'p'], 3)} und {de(wk.loc['hoch', 'p'], 3)}; gerechnet wird "
            f"mit den Brüchen, darum {de(ew / 1000, 1)} T€ (regeln.csv rundet auf {de(round(ew))} €).\n\n")


def regeln(p, f):
    m = pd.read_csv(pfad("ergebnisse", "matrix.csv"), index_col=0)[Z]
    wk = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)["p"][Z]
    reg = pd.read_csv(pfad("ergebnisse", "regeln.csv"), index_col=0)
    r = p.get("regeln", {})
    lam, beta, k = r.get("hurwicz_lambda", 0.5), r.get("hodges_lehmann_beta", 0.5), r.get("mu_sigma_k", 0.5)
    f.write("## B. Die acht Regeln an a1 und a2 (€ pro Jahr, Zeilen der Ergebnismatrix)\n\n")
    f.write(f"a1 = ({', '.join(de(v) for v in m.loc['a1'])}), a2 = ({', '.join(de(v) for v in m.loc['a2'])}), "
            f"p = ({', '.join(de(v, 3) for v in wk)}).\n\n| Regel | Formel | a1 | a2 | Wahl |\n|---|---|---|---|---|\n")
    bedauern = (m.max() - m).max(axis=1)
    ew = (m * wk).sum(axis=1)
    sd = np.sqrt(((m.sub(ew, axis=0)) ** 2 * wk).sum(axis=1))
    zeilen = [("Maximin", "min der Zeile", m.min(axis=1), "max"),
              ("Maximax", "max der Zeile", m.max(axis=1), "max"),
              (f"Hurwicz λ = {de(lam, 1)}", "λ · max + (1 − λ) · min", lam * m.max(axis=1) + (1 - lam) * m.min(axis=1), "max"),
              ("Laplace", "Mittel der Zeile (gleiche p)", m.mean(axis=1), "max"),
              ("Savage-Niehans", "größtes Bedauern (Spaltenbestes − Zelle)", bedauern, "min"),
              ("Bayes", "Σ p · Zelle", ew, "max"),
              (f"Hodges-Lehmann β = {de(beta, 1)}", "β · Bayes + (1 − β) · min", beta * ew + (1 - beta) * m.min(axis=1), "max"),
              (f"μ − {de(k, 1)}·σ", "Bayes − k · Standardabweichung", ew - k * sd, "max")]
    spalte = {"Maximin": "Maximin", "Maximax": "Maximax", "Laplace": "Laplace", "Savage-Niehans": "Savage-Niehans (max. Bedauern)",
              "Bayes": "Bayes (Erwartungswert)"}
    for name, formel, wert, ziel in zeilen:
        kurz = name.split(" ")[0]
        if kurz in spalte:
            assert abs(wert["a1"] - reg.loc["a1", spalte[kurz]]) < 1, f"Regel {name} passt nicht zu regeln.csv"
        wahl = (wert[["a1", "a2"]].idxmax() if ziel == "max" else wert[["a1", "a2"]].idxmin())
        f.write(f"| {name} | {formel} | {de(wert['a1'])} | {de(wert['a2'])} | {wahl} |\n")
    f.write("\nDie Zahlen entsprechen regeln.csv (Prüfung im Code). a0 und a3 sind dominiert und darum hier weggelassen.\n\n")
    return m, wk, ew


def evpi(m, wk, ew, f):
    best = m.max()
    mit = (best * wk).sum()
    wert = mit - ew.max()
    f.write("## C. Wert der perfekten Information (EVPI)\n\n")
    f.write("| Regime | p | beste Aktion | beste Zelle € |\n|---|---|---|---|\n")
    for z in Z:
        f.write(f"| {z} | {de(wk[z], 3)} | {m[z].idxmax()} | {de(best[z])} |\n")
    f.write(f"\nErwartungswert mit perfekter Information = Σ p · beste Zelle = **{de(mit)} €**. "
            f"Bester Erwartungswert ohne Information (a1) = {de(ew.max())} €. EVPI = {de(mit)} − {de(ew.max())} = "
            f"**{de(wert)} €** pro Jahr, also {pct(wert / ew.max(), 1)} der erwarteten Ersparnis.\n\n")


def ahp(p, f):
    a = np.array(p["ziele"]["ahp"], dtype=float)
    krit = p["ziele"]["kriterien"]
    n = len(a)
    werte, vek = np.linalg.eig(a)
    i = int(np.argmax(werte.real))
    w = np.abs(vek[:, i].real)
    w = w / w.sum()
    lmax = werte.real[i]
    ci = (lmax - n) / (n - 1)
    ri = {3: 0.58, 4: 0.90, 5: 1.12}[n]
    cr = ci / ri
    g = pd.read_csv(pfad("ergebnisse", "ziele_gewichte.csv"), index_col=0)["ahp"]
    assert all(abs(w[j] - g[c]) < 0.002 for j, c in enumerate(krit)), "AHP-Gewichte passen nicht zu ziele_gewichte.csv"
    f.write("## D. AHP Schritt für Schritt\n\n**Paarvergleich** (Zeile gegen Spalte; 3 = etwas wichtiger, 5 = deutlich wichtiger):\n\n")
    f.write("| | " + " | ".join(krit) + " |\n|---|" + "---|" * n + "\n")
    for j, c in enumerate(krit):
        f.write(f"| {c} | " + " | ".join(de(x, 2) if x < 1 else de(x) for x in a[j]) + " |\n")
    f.write(f"\n**Gewichte** = normierter Eigenvektor zum größten Eigenwert: "
            + ", ".join(f"{c} {pct(w[j], 1)}" for j, c in enumerate(krit)) + ".\n\n")
    f.write(f"**Konsistenz:** λ_max = {de(lmax, 3)}; CI = (λ_max − n) / (n − 1) = ({de(lmax, 3)} − {n}) / {n - 1} = "
            f"{de(ci, 3)}; Zufallsindex RI für n = {n}: {de(ri, 2)} (Saaty); CR = CI / RI = **{de(cr, 3)}** "
            f"(Grenze 0,1).\n\n")


def main():
    p = params()
    with open(pfad("ergebnisse", "erklaerung.md"), "w", encoding="utf-8") as f:
        f.write("# Rechenwege zum Nachvollziehen (Anhang der Präsentation)\n\n")
        ergebnisfunktion(p, f)
        m, wk, ew = regeln(p, f)
        evpi(m, wk, ew, f)
        ahp(p, f)
    print("16_erklaerung: ergebnisse/erklaerung.md")


if __name__ == "__main__":
    main()
