"""Schritt 19 (K3, K6, K9): Eigenes Merkmal „Tal-Lage“ und Prüfung der Schnittstelle Matrix → Zielsystem.

Paketverantwortung (Prüfung und Entscheidung): R3 Susan Jaturat. Ergänzt am 16.12.2026.

A. Merkmal Tal-Lage: Anteil der Nächte einer Woche, in denen 3 Uhr der günstigste Start ist (Aggregation
   Nacht → Woche). Fachlich: Fest 3 Uhr kann gegen die Wochenplanung nur verlieren, wenn das Nachttal woanders
   liegt. Geprüft wird, ob es den Unterschied a1 − a2 je Woche besser erklärt als die Preisregime:
   Modelle nur im Training geschätzt, Güte als R² in den ungesehenen Testwochen (Bezug: Trainingsmittel),
   Unsicherheit des Vorsprungs per Block-Bootstrap (Blocklänge 4, Seed aus params.yaml).
   Gegenprobe: Lässt sich die Tal-Lage aus der Vorwoche vorhersagen? Nur dann könnte die Wochenplanung sie nutzen.
B. Schnittstelle zu R4: Hält der Sieger im AHP und im Scoring (Caro, Schritt 14), wenn statt des Erwartungswerts
   jede der 2.000 Bootstrap-Stichproben der Matrix (Schritt 9) als Kriterium Ersparnis eingesetzt wird?
Ausgabe: ergebnisse/tallage.md, ergebnisse/tallage.csv
"""
import numpy as np
import pandas as pd

from gemeinsam import de, params, pct, pfad

FEST_H = 3
L, B = 4, 2000
KRIT = ["Ersparnis", "Nachtbelastung", "Planbarkeit", "Planungsaufwand"]
RICHTUNG = {"Ersparnis": 1, "Nachtbelastung": -1, "Planbarkeit": 1, "Planungsaufwand": -1}


def wochen():
    wo = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"), parse_dates=["woche"])
    wo = wo[wo["periode"].isin(["training", "test"])]
    w = wo.pivot_table(index=["woche", "periode", "zustand"], columns="aktion",
                       values="ersparnis_eur").reset_index().sort_values("woche").reset_index(drop=True)
    w["d"] = w["a1"] - w["a2"]
    nm = pd.read_csv(pfad("data", "processed", "nacht_merkmale.csv"), parse_dates=["nacht"])
    nm["woche"] = nm["nacht"] - pd.to_timedelta(nm["nacht"].dt.weekday, unit="D")
    nm["tal3"] = (nm["bester_start_h"] == FEST_H).astype(float)
    tal = nm.groupby("woche")["tal3"].mean().rename("tal").reset_index()
    w = w.merge(tal, on="woche", how="left")
    w["tal_vorwoche"] = w["tal"].shift(1)
    assert w["tal"].notna().all()
    return w


def r2_oos(pred, y, bezug):
    return 1 - ((y - pred) ** 2).sum() / ((y - bezug) ** 2).sum()


def nutzwert(tab, gewicht):
    s = 0
    for c in KRIT:
        lo, hi = tab[c].min(), tab[c].max()
        n = (tab[c] - lo) / (hi - lo) if RICHTUNG[c] > 0 else (hi - tab[c]) / (hi - lo)
        s = s + gewicht[c] * n
    return s


def main():
    p = params()
    w = wochen()
    tr, te = w[w["periode"] == "training"], w[w["periode"] == "test"]
    bezug = tr["d"].mean()

    # A. Regime gegen Tal-Lage, im Training geschätzt, im Test gemessen
    p_reg = te["zustand"].map(tr.groupby("zustand")["d"].mean()).to_numpy()
    b = np.polyfit(tr["tal"], tr["d"], 1)
    p_tal = np.polyval(b, te["tal"])
    y = te["d"].to_numpy()
    r2_reg, r2_tal = r2_oos(p_reg, y, bezug), r2_oos(p_tal, y, bezug)
    r2_reg_tr = 1 - ((tr["d"] - tr["zustand"].map(tr.groupby("zustand")["d"].mean())) ** 2).sum() / ((tr["d"] - bezug) ** 2).sum()
    r2_tal_tr = 1 - ((tr["d"] - np.polyval(b, tr["tal"])) ** 2).sum() / ((tr["d"] - bezug) ** 2).sum()
    rng = np.random.default_rng([p["seed"], 19])
    n = len(te)
    vors = np.empty(B)
    for i in range(B):
        idx = np.concatenate([np.arange(a, a + L) for a in rng.integers(0, n - L + 1, int(np.ceil(n / L)))])[:n]
        vors[i] = r2_oos(p_tal[idx], y[idx], bezug) - r2_oos(p_reg[idx], y[idx], bezug)
    ci = np.percentile(vors, [2.5, 97.5])
    anteil = float((vors > 0).mean())
    klassen = pd.cut(w["tal"], [-0.01, 3 / 7, 1.0], labels=["selten (höchstens 3 von 7 Nächten)", "oft (mindestens 4 von 7 Nächten)"])
    profil = w.groupby(klassen, observed=False)["d"].agg(["mean", "count"])
    r_vorw_tal = float(w["tal"].corr(w["tal_vorwoche"]))
    r_vorw_d = float(w["d"].corr(w["tal_vorwoche"]))

    # B. Schnittstelle: AHP und Scoring mit jeder Bootstrap-Stichprobe der Matrix
    k = pd.read_csv(pfad("ergebnisse", "ziele_kriterien.csv"), index_col=0).loc[["a0", "a1", "a2'", "a3'"]]
    g = pd.read_csv(pfad("ergebnisse", "ziele_gewichte.csv"), index_col=0)
    bs = pd.read_csv(pfad("ergebnisse", "methode_bootstrap.csv"))
    ew = pd.read_csv(pfad("ergebnisse", "regeln.csv"), index_col=0)["Bayes (Erwartungswert)"]
    off = {"a2'": k.loc["a2'", "Ersparnis"] - ew["a2"], "a3'": k.loc["a3'", "Ersparnis"] - ew["a3"]}
    sieg = {"ahp": [], "scoring": []}
    abstand = []
    for r in bs.itertuples(index=False):
        t = k.copy()
        t.loc["a0", "Ersparnis"], t.loc["a1", "Ersparnis"] = r.a0, r.a1
        t.loc["a2'", "Ersparnis"], t.loc["a3'", "Ersparnis"] = r.a2 + off["a2'"], r.a3 + off["a3'"]
        for wn in sieg:
            s = nutzwert(t, g[wn])
            sieg[wn].append(s.idxmax())
            if wn == "ahp":
                abstand.append(s["a1"] - s.drop("a1").max())
    a1_ahp = float(np.mean(np.array(sieg["ahp"]) == "a1"))
    a1_sc = float(np.mean(np.array(sieg["scoring"]) == "a1"))
    basis = nutzwert(k, g["ahp"])

    rows = [("r2_test_regime", r2_reg), ("r2_test_tallage", r2_tal), ("r2_train_regime", r2_reg_tr),
            ("r2_train_tallage", r2_tal_tr), ("vorsprung_ci_unten", ci[0]), ("vorsprung_ci_oben", ci[1]),
            ("vorsprung_anteil_pos", anteil), ("steigung_eur_woche", b[0]), ("r_vorwoche_tal", r_vorw_tal),
            ("r_vorwoche_d", r_vorw_d), ("ahp_a1_anteil", a1_ahp), ("scoring_a1_anteil", a1_sc),
            ("ahp_abstand_min", float(np.min(abstand))), ("ahp_basis_a1", basis["a1"]), ("ahp_basis_zweiter", basis.drop("a1").max())]
    pd.DataFrame(rows, columns=["kennzahl", "wert"]).to_csv(pfad("ergebnisse", "tallage.csv"), index=False)

    with open(pfad("ergebnisse", "tallage.md"), "w", encoding="utf-8") as f:
        f.write("# Tal-Lage und Schnittstelle zum Zielsystem (Schritt 19, R3)\n\n")
        f.write("## A. Eigenes Merkmal Tal-Lage\n\n")
        f.write(f"Tal-Lage = Anteil der Nächte einer Woche, in denen {FEST_H} Uhr der günstigste Start ist "
                f"(Mittel {pct(w['tal'].mean())}, {len(w)} Wochen). Zielgröße: a1 − a2 in € je Woche.\n\n")
        f.write("| Merkmal | R² Training | R² Testwochen (ungesehen) |\n|---|---|---|\n")
        f.write(f"| Preisregime (Max, Schritt 3) | {de(r2_reg_tr, 3)} | {de(r2_reg, 3)} |\n")
        f.write(f"| Tal-Lage (Schritt 19) | {de(r2_tal_tr, 3)} | {de(r2_tal, 3)} |\n\n")
        f.write(f"Vorsprung der Tal-Lage im Test (Block-Bootstrap, {de(B)} Stichproben, Blocklänge {L}): "
                f"{de(ci[0], 3)} bis {de(ci[1], 3)} (95 %), größer 0 in {pct(anteil, 1)}. Im Training sind beide gleich gut; "
                "der Vorsprung zeigt sich erst in den ungesehenen Wochen.\n\n")
        f.write("| Tal bei 3 Uhr | Wochen | a1 − a2 € je Woche |\n|---|---|---|\n")
        for lab, r in profil.iterrows():
            f.write(f"| {lab} | {int(r['count'])} | {de(r['mean'], 1)} |\n")
        f.write(f"\nGegenprobe (negativ, offen berichtet): Aus der Vorwoche ist die Tal-Lage kaum vorhersagbar "
                f"(r = {de(r_vorw_tal, 2)}), mit a1 − a2 hängt sie dann gar nicht mehr zusammen (r = {de(r_vorw_d, 2)}). "
                "Die Wochenplanung kann deshalb nicht wissen, wo das Tal der nächsten Woche liegt: Das erklärt, warum sie "
                "keinen gesicherten Vorteil hat, und stützt fest 3 Uhr.\n\n")
        f.write("## B. Schnittstelle Matrix → Zielsystem (R4)\n\n")
        f.write(f"Statt des Erwartungswerts wird jede der {de(len(bs))} Bootstrap-Stichproben der Matrix als Kriterium "
                f"Ersparnis in Caros AHP und Scoring eingesetzt. Fest 3 Uhr gewinnt im AHP in {pct(a1_ahp, 1)}, "
                f"im Scoring in {pct(a1_sc, 1)} der Stichproben; kleinster Abstand zum Zweiten {de(float(np.min(abstand)), 3)} "
                f"(Basis {de(basis['a1'], 3)} gegen {de(basis.drop('a1').max(), 3)}). Die Empfehlung des Zielsystems hängt "
                "nicht an der Unsicherheit der Matrix.\n")

    assert r2_tal > r2_reg and ci[0] > 0
    assert abs(r_vorw_d) < 0.2
    assert a1_ahp == 1.0 and a1_sc == 1.0
    print("Schritt 19: Tal-Lage und Schnittstelle geprüft")


if __name__ == "__main__":
    main()
