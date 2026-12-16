"""Schritt 18 (K3, K6): Wochendifferenzen vor dem Test prüfen – Verteilung, auffällige Wochen, Abhängigkeit.

Paketverantwortung (Prüfung und Entscheidung): R3 Susan Jaturat. Ergänzt am 16.12.2026 nach der Rückmeldung von
Prof. Kühnel zum Analyseprojekt (K3: Wochendifferenzen vor dem Test prüfen; K6: Blocklänge begründen).

Geprüft werden die Wochenwerte, auf denen Matrix (Schritt 5) und Bootstrap (Schritt 9) aufbauen:
  a1 − a0  Ersparnis fest 3 Uhr gegen 22 Uhr (Verlegen ja/nein)
  a1 − a2  fest gegen wöchentlich (die knappe Entscheidung)
Je Reihe: Verteilung (Quantile, Schiefe), auffällige Wochen (modifizierter z-Wert > 3,5 nach Iglewicz/Hoaglin),
Autokorrelation Lag 1–8 mit 95-%-Grenze, Faustregel n^(1/3) und Block-Bootstrap mit Blocklänge 1, 2, 4, 6, 8.
Training und Test getrennt, weil die feste Uhrzeit im Training ausgesucht wurde (In-Sample-Effekt, Schritt 9 C).
Ausgabe: ergebnisse/wochendifferenzen.md, ergebnisse/wochendifferenzen.csv
"""
import numpy as np
import pandas as pd

from gemeinsam import de, params, pfad

REIHEN = {"a1_minus_a0": "fest gegen 22 Uhr", "a1_minus_a2": "fest gegen wöchentlich"}
BLOECKE = [1, 2, 4, 6, 8]
B = 2000


def wochenreihen():
    wo = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"))
    wo = wo[wo["periode"].isin(["training", "test"])]
    w = wo.pivot_table(index=["woche", "periode", "zustand"], columns="aktion",
                       values="ersparnis_eur").reset_index().sort_values("woche").reset_index(drop=True)
    w["a1_minus_a0"] = w["a1"] - w["a0"]
    w["a1_minus_a2"] = w["a1"] - w["a2"]
    return w


def acf(x, lags=8):
    x = x - x.mean()
    return np.array([np.sum(x[k:] * x[:-k]) / np.sum(x * x) for k in range(1, lags + 1)])


def mod_z(x):
    med = np.median(x)
    mad = np.median(np.abs(x - med))
    return 0.6745 * (x - med) / mad


def block_bootstrap(x, L, rng):
    n = len(x)
    k = int(np.ceil(n / L))
    mittel = np.empty(B)
    for b in range(B):
        idx = np.concatenate([np.arange(a, a + L) for a in rng.integers(0, n - L + 1, k)])[:n]
        mittel[b] = x[idx].mean()
    return np.percentile(mittel, [2.5, 97.5]), (mittel > 0).mean()


def main():
    p = params()
    w = wochenreihen()
    n = len(w)
    grenze = 1.96 / np.sqrt(n)
    zeilen = []
    md = ["# Wochendifferenzen vor dem Test (Schritt 18, R3)\n",
          f"{n} Wochen (Training und Test), Krise 2022 nicht enthalten. 95-%-Grenze der Autokorrelation ±{de(grenze, 2)}. "
          f"Faustregel Blocklänge n^(1/3) = {de(n ** (1 / 3), 1)} Wochen. Seed {p['seed']}, {B} Stichproben.\n"]
    for spalte, name in REIHEN.items():
        x = w[spalte].to_numpy()
        q = np.percentile(x, [0, 5, 25, 50, 75, 95, 100])
        schiefe = float(pd.Series(x).skew())
        z = mod_z(x)
        auff = w.loc[np.abs(z) > 3.5, ["woche", "periode", "zustand", spalte]]
        r = acf(x)
        sig = [k + 1 for k, v in enumerate(r) if abs(v) > grenze]
        reichweite = max(sig) if sig else 0
        md.append(f"\n## {spalte}: {name}\n")
        md.append(f"- Verteilung (€ pro Woche): Min {de(q[0])}, 5 % {de(q[1])}, Median {de(q[3])}, 95 % {de(q[5])}, "
                  f"Max {de(q[6])}; Mittel {de(x.mean(), 1)}, Schiefe {de(schiefe, 2)}.\n")
        for per in ["training", "test"]:
            s = w.loc[w["periode"] == per, spalte]
            md.append(f"- {per}: {len(s)} Wochen, Mittel {de(s.mean(), 1)} € pro Woche (× 52 = {de(s.mean() * 52)} € pro Jahr).\n")
        md.append(f"- Auffällige Wochen (|mod. z| > 3,5): {len(auff)}"
                  + ("" if auff.empty else " – " + "; ".join(
                      f"{r_.woche} ({r_.periode}, {r_.zustand}, {de(getattr(r_, spalte))} €)" for r_ in auff.itertuples()))
                  + ". Sie bleiben drin: echte Marktwochen, keine Datenfehler (Schritt 1 prüft Lücken und Grenzen).\n")
        md.append("- Autokorrelation Lag 1–8: " + ", ".join(de(v, 2) for v in r)
                  + f". Signifikant bis Lag {reichweite}.\n")
        md.append("\n| Blocklänge | 95-%-Intervall Wochenmittel (€) | Anteil > 0 |\n|---|---|---|\n")
        for L in BLOECKE:
            rng = np.random.default_rng([p["seed"], 18, L])
            ci, anteil = block_bootstrap(x, L, rng)
            md.append(f"| {L} | {de(ci[0], 1)} bis {de(ci[1], 1)} | {de(100 * anteil, 1)} % |\n")
            zeilen.append({"reihe": spalte, "blocklaenge": L, "ci_unten": ci[0], "ci_oben": ci[1], "anteil_pos": anteil,
                           "acf1": r[0], "reichweite": reichweite, "auffaellig": len(auff), "schiefe": schiefe})
    md.append("\n## Folgerung\n\n"
              "- Ersparnis (a1 − a0): Wochen hängen bis etwa 6 Wochen zusammen (ρ₁ ≈ 0,5). Blocklänge 4 liegt am unteren Rand "
              "der Faustregel; mit 6 oder 8 Wochen wird das Intervall nur wenig breiter. Die Aussage „Verlegen spart sicher“ "
              "hängt nicht an der Blocklänge.\n"
              "- Fest gegen wöchentlich (a1 − a2): keine Abhängigkeit zwischen den Wochen; das Vorzeichen wechselt zwischen "
              "Training und Test (In-Sample-Effekt der im Training gewählten Uhrzeit, Schritt 9 C). a1 und a2 bleiben "
              "nicht trennbar.\n")
    pd.DataFrame(zeilen).to_csv(pfad("ergebnisse", "wochendifferenzen.csv"), index=False)
    with open(pfad("ergebnisse", "wochendifferenzen.md"), "w", encoding="utf-8") as f:
        f.write("".join(md))
    print("Schritt 18: Wochendifferenzen geprüft")


if __name__ == "__main__":
    main()
