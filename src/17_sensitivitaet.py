"""Schritt 17 (K2, K6): Wie groß müsste ein Datenfehler sein, damit die Wahl kippt?

Paketverantwortung (Prüfung und Entscheidung): R3 Susan Jaturat. Ergänzt am 16.12.2026 nach der Rückmeldung von
Prof. Kühnel zum Analyseprojekt (Kriterium 2: zeigen, dass die Datenauswahl das Ergebnis nicht treibt).

A. Robuste Entscheidungen: Verlegen gegen 22 Uhr (a1 − a0) und täglich gegen fest (a1 − a3).
B. Knappe Entscheidung fest gegen wöchentlich (a1 − a2): Fehler in einer Zelle, der die Bayes-Wahl kippt
   (Vorsprung ÷ p des Regimes), und Anteil der Wochen im Regime „niedrig“, ab dem Bayes a2 wählt
   (übrige Regime im heutigen Verhältnis).
C. Datenauswahl: Matrix nur aus Training oder nur aus Test (gleiche Zustände). Hält die Wahl?
Ausgabe: ergebnisse/sensitivitaet.md, ergebnisse/sensitivitaet.csv
"""
import pandas as pd

from gemeinsam import de, pct, pfad

ZUST = ["niedrig", "mittel", "hoch"]


def erwartung(zeile, p):
    return sum(p[z] * zeile[z] for z in ZUST)


def main():
    m = pd.read_csv(pfad("ergebnisse", "matrix.csv")).set_index("aktion")
    w = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv")).set_index("zustand")
    p = w["p"].to_dict()
    ew = {a: erwartung(m.loc[a], p) for a in m.index}

    # A. robuste Entscheidungen
    verlegen = ew["a1"] - ew["a0"]
    abstand_a3 = {z: m.loc["a1", z] - m.loc["a3", z] for z in ZUST}

    # B. fest gegen wöchentlich
    vorsprung = ew["a1"] - ew["a2"]
    zellfehler = {z: vorsprung / p[z] for z in ZUST}
    d = {z: m.loc["a1", z] - m.loc["a2", z] for z in ZUST}
    rest = (d["mittel"] * w.loc["mittel", "wochen"] + d["hoch"] * w.loc["hoch", "wochen"]) / (
        w.loc["mittel", "wochen"] + w.loc["hoch", "wochen"])
    q_kipp = rest / (rest - d["niedrig"])

    # C. Datenauswahl: Matrix je Zeitraum
    wo = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"))
    wo = wo[wo["periode"].isin(["training", "test"])]
    je = (wo.groupby(["periode", "aktion", "zustand"])["ersparnis_eur"].mean() * 52).unstack("zustand")[ZUST]
    stabil = {}
    for per in ["training", "test"]:
        t = je.loc[per]
        stabil[per] = {
            "verlegen_spart_ueberall": bool((t.loc["a1"] > 0).all() and (t.loc["a2"] > 0).all()),
            "a3_dominiert": bool((t.loc["a3"] < t.loc["a1"]).all()),
        }

    rows = [("verlegen_ew", verlegen), ("a1_minus_a2_ew", vorsprung), ("q_kipp_niedrig", q_kipp),
            ("q_heute_niedrig", p["niedrig"])]
    rows += [(f"zellfehler_{z}", zellfehler[z]) for z in ZUST]
    rows += [(f"zellfehler_anteil_{z}", zellfehler[z] / m.loc["a1", z]) for z in ZUST]
    rows += [(f"abstand_a1_a3_{z}", abstand_a3[z]) for z in ZUST]
    pd.DataFrame(rows, columns=["kennzahl", "wert"]).to_csv(pfad("ergebnisse", "sensitivitaet.csv"), index=False)

    with open(pfad("ergebnisse", "sensitivitaet.md"), "w", encoding="utf-8") as f:
        f.write("# Sensitivität der Entscheidung (Schritt 17, R3)\n\n")
        f.write("## A. Robuste Entscheidungen\n\n")
        f.write(f"- Verlegen gegen 22 Uhr: Erwartungswert a1 {de(verlegen)} € pro Jahr. Ein Fehler müsste die ganze "
                f"Ersparnis aufzehren (100 %), damit die Wahl kippt.\n")
        f.write("- Täglich gegen fest: a1 liegt in jedem Regime vorn, um "
                + ", ".join(f"{de(abstand_a3[z])} € ({z})" for z in ZUST) + ".\n\n")
        f.write("## B. Fest gegen wöchentlich\n\n")
        f.write(f"- Vorsprung a1 vor a2 im Erwartungswert: {de(vorsprung, 1)} € pro Jahr.\n")
        f.write("- Fehler in einer Zelle von a1, der die Bayes-Wahl kippt: "
                + ", ".join(f"{z} {de(zellfehler[z])} € ({pct(zellfehler[z] / m.loc['a1', z], 1)})" for z in ZUST)
                + ". Die Matrix ist nur auf 0,1 T€ genau: a1 und a2 sind nicht trennbar.\n")
        f.write(f"- Anteil der Wochen im Regime niedrig, ab dem Bayes a2 wählt: {pct(q_kipp, 1)} "
                f"(heute {pct(p['niedrig'], 1)}).\n\n")
        f.write("## C. Datenauswahl\n\n")
        for per in ["training", "test"]:
            s = stabil[per]
            f.write(f"- Nur {per}: Verlegen spart in jedem Regime: {'ja' if s['verlegen_spart_ueberall'] else 'nein'}; "
                    f"a3 in jedem Regime hinter a1: {'ja' if s['a3_dominiert'] else 'nein'}.\n")

    # Prüfungen gegen die Folienwerte (Erklärfolie A22b)
    assert abs(vorsprung - 159.4) < 1, vorsprung
    assert abs(q_kipp - 0.482) < 0.001, q_kipp
    assert min(abstand_a3.values()) > 33_000
    assert all(v for s in stabil.values() for v in s.values())
    print("Schritt 17: Sensitivität geschrieben")


if __name__ == "__main__":
    main()
