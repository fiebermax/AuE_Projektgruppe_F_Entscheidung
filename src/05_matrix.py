"""Schritt 5: Ergebnismatrix e_ij = erwartete Nettoersparnis von Aktion i gegenüber a0 im Zustand j, € pro Jahr.

Paketverantwortung (Prüfung und Entscheidung): R3 Susan Jaturat. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

e_ij = Ø Wochenersparnis (Strom + Personal + Bereitschaft gegenüber a0) aller Wochen im Zustand j × 52.
Grundlage: alle Wochen ohne Krise (Training + Test). Kontrolle: dieselbe Matrix nur aus Test bzw. nur aus Training.
Wahrscheinlichkeiten p_j: relative Häufigkeit der Zustände in denselben Wochen.
Vertragsfall als zweiter Umweltzustand: Hauptfall (nachts 100 % Day-Ahead, vom Entscheider bestätigt) und Vertragsfall
(nur 30 % am Spot, 70 % im Festpreisband). Im Vertragsfall wirkt das Verschieben nur auf 30 % der Strommenge; Personal
und Bereitschaft bleiben gleich. Geprüft wird, ob die Wahl an der Wahrscheinlichkeit des Vertragsfalls hängt.
Ausgabe: ergebnisse/matrix.csv, ergebnisse/matrix_vertrag.csv, ergebnisse/matrix.md, ergebnisse/grafiken/02_ergebnismatrix.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gemeinsam import params, pfad  # noqa: E402

Z = ["niedrig", "mittel", "hoch"]
NAMEN = {"a0": "a0 Unterlassen (22 Uhr)", "a1": "a1 Feste Uhrzeit", "a2": "a2 Wochenplanung", "a3": "a3 Tagesplanung"}


def matrix(aw, perioden):
    d = aw[aw["periode"].isin(perioden)]
    e = d.groupby(["aktion", "zustand"])["ersparnis_eur"].mean().unstack()[Z] * 52
    n = d[d["aktion"] == "a0"]["zustand"].value_counts().reindex(Z)
    return e, n / n.sum(), n


def matrix_vertrag(aw, perioden, faktor):
    """Ersparnis je Zustand, wenn nur der Anteil `faktor` der Strommenge am Spot gekauft wird (Personal unverändert)."""
    d = aw[aw["periode"].isin(perioden)]
    a0 = d[d["aktion"] == "a0"].set_index("woche")[["strom_eur", "personal_eur", "bereitschaft_eur"]]
    zeilen = {}
    for a, g in d.groupby("aktion"):
        g = g.set_index("woche")
        s = (faktor * (a0["strom_eur"] - g["strom_eur"]) + (a0["personal_eur"] - g["personal_eur"])
             + (a0["bereitschaft_eur"] - g["bereitschaft_eur"]))
        zeilen[a] = s.groupby(g["zustand"]).mean().reindex(Z) * 52
    return pd.DataFrame(zeilen).T


def dominanz(e):
    out = []
    for i in e.index:
        for k in e.index:
            if i != k and (e.loc[i] >= e.loc[k]).all() and (e.loc[i] > e.loc[k]).any():
                out.append((i, k))
    return out


def main():
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"))
    e, pj, n = matrix(aw, ["training", "test"])
    e_te, _, n_te = matrix(aw, ["test"])
    e_tr, _, _ = matrix(aw, ["training"])
    e.round(0).to_csv(pfad("ergebnisse", "matrix.csv"))
    r = params()["reinigung"]
    f_v = r["spot_anteil_vertragsfall"] / r["spot_anteil_nacht"]
    e_v = matrix_vertrag(aw, ["training", "test"], f_v)
    assert (matrix_vertrag(aw, ["training", "test"], 1.0)[Z] - e[Z]).abs().max().max() < 1e-6  # Faktor 1 = Matrix
    e6 = pd.concat({"Hauptfall 100 %": e[Z], f"Vertragsfall {r['spot_anteil_vertragsfall'] * 100:.0f} %": e_v[Z]}, axis=1)
    e6.round(0).to_csv(pfad("ergebnisse", "matrix_vertrag.csv"))
    pd.DataFrame({"p": pj, "wochen": n}).to_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"))
    with open(pfad("ergebnisse", "matrix.md"), "w", encoding="utf-8") as f:
        f.write("# Ergebnismatrix: Nettoersparnis gegenüber a0 in € pro Jahr\n\n")
        for titel, m in [("Training + Test (Modell)", e), ("nur Test 2025–10/2026 (Holdout)", e_te),
                         ("nur Training 2023–24", e_tr)]:
            f.write(f"## {titel}\n\n| Aktion | " + " | ".join(Z) + " |\n|---|---|---|---|\n")
            for a in m.index:
                f.write(f"| {NAMEN[a]} | " + " | ".join(f"{m.loc[a, z]:,.0f}".replace(",", ".") for z in Z) + " |\n")
            f.write("\n")
        f.write("Wahrscheinlichkeiten (Training + Test): "
                + ", ".join(f"{z} {pj[z]:.3f} ({int(n[z])} Wochen)" for z in Z) + "\n\n")
        f.write("Dominanz (i dominiert k): " + (", ".join(f"{i} ≻ {k}" for i, k in dominanz(e)) or "keine") + "\n")
        # Vertragsfall als Umweltzustand (R3): sechs Spalten = Regime × Vertragsfall
        ew_h, ew_v = (e[Z] * pj).sum(axis=1), (e_v[Z] * pj).sum(axis=1)
        vf = f"{r['spot_anteil_vertragsfall'] * 100:.0f} %"
        f.write(f"\n## Vertragsfall als Umweltzustand (R3)\n\n"
                f"Hauptfall: nachts 100 % Day-Ahead (vom Entscheider am 11.12.2026 bestätigt). Vertragsfall: nur {vf} der "
                f"Reinigung am Spot, der Rest im Festpreisband; das Verschieben wirkt dann nur auf {vf} der Strommenge, "
                "Personal und Bereitschaft bleiben gleich. Nettoersparnis gegenüber a0 in € pro Jahr.\n\n"
                "| Aktion | " + " | ".join(f"{z} (100 %)" for z in Z) + " | " + " | ".join(f"{z} ({vf})" for z in Z)
                + " | Bayes 100 % | Bayes " + vf + " |\n|" + "---|" * 9 + "\n")
        for a in e.index:
            f.write(f"| {NAMEN[a]} | " + " | ".join(f"{e.loc[a, z]:,.0f}".replace(",", ".") for z in Z) + " | "
                    + " | ".join(f"{e_v.loc[a, z]:,.0f}".replace(",", ".") for z in Z) + " | "
                    + f"{ew_h[a]:,.0f}".replace(",", ".") + " | " + f"{ew_v[a]:,.0f}".replace(",", ".") + " |\n")
        e6m = pd.concat([e[Z], e_v[Z].add_suffix("_v")], axis=1)
        dom6 = dominanz(e6m)
        # Bayes über alle sechs Zustände für jede Wahrscheinlichkeit q des Vertragsfalls
        qs = np.linspace(0, 1, 101)
        wahl_q = {(ew_h * (1 - q) + ew_v * q).idxmax() for q in qs}
        spart_alle = [a for a in e.index if a != "a0" and (e6m.loc[a] > 0).all()]
        verliert_v = [a for a in e.index if a != "a0" and (e_v.loc[a, Z] < 0).all()]
        def eur(x):
            return f"{x:,.0f}".replace(",", ".")
        f.write(f"\nDominanz über alle sechs Zustände: " + (", ".join(f"{i} ≻ {k}" for i, k in dom6) or "keine") + ". "
                f"In allen sechs Zuständen sparen: {' und '.join(spart_alle) or 'keine'}; im Vertragsfall in jedem Regime "
                f"mit Verlust: {', '.join(verliert_v) or 'keine'}. Bayes wählt im Hauptfall {ew_h.idxmax()} "
                f"({eur(ew_h.max())} €), im Vertragsfall {ew_v.idxmax()} ({eur(ew_v.max())} €). Über alle "
                f"Wahrscheinlichkeiten q des Vertragsfalls von 0 bis 1 wählt Bayes: {', '.join(sorted(wahl_q))}. "
                + ("Die Wahl hängt damit nicht an der Vertragsfrage, nur die Höhe der Ersparnis.\n"
                   if len(wahl_q) == 1 else "**Die Wahl hängt an der Wahrscheinlichkeit des Vertragsfalls.**\n"))
        # Stabilitätsprüfung (Paket R3): Hält die Aussage der Matrix in beiden Zeiträumen einzeln?
        f.write("\n## Stabilitätsprüfung: Training gegen Test (R3)\n\n"
                "Gleiche Wahrscheinlichkeiten p (Training + Test), Matrix je Zeitraum getrennt.\n\n"
                "| Prüfung | nur Training 2023–24 | nur Test 2025–10/2026 |\n|---|---|---|\n")
        stab = {}
        for name, m in (("training", e_tr), ("test", e_te)):
            ew = m.mul(pj, axis=1).sum(axis=1)
            stab[name] = {
                "ew": ew,
                "vorn": [z for z in Z if m.loc["a1", z] > m.loc["a2", z]],
                "a3_dom": ("a1", "a3") in dominanz(m) and ("a2", "a3") in dominanz(m),
                "ueber_a0": bool((m.loc[["a1", "a2"]] > 0).all().all()),
            }
        ja = {True: "ja", False: "nein"}
        f.write("| Erwartungswert a1 / a2 / a3 € | " + " | ".join(
            " / ".join(f"{stab[t]['ew'][a]:,.0f}".replace(",", ".") for a in ("a1", "a2", "a3"))
            for t in ("training", "test")) + " |\n")
        f.write("| a1 und a2 sparen in jedem Regime | " + " | ".join(ja[stab[t]["ueber_a0"]] for t in ("training", "test")) + " |\n")
        f.write("| a3 von a1 und a2 dominiert | " + " | ".join(ja[stab[t]["a3_dom"]] for t in ("training", "test")) + " |\n")
        f.write("| Regime, in denen a1 vor a2 liegt | " + " | ".join(
            (", ".join(stab[t]["vorn"]) or "keines") + f" ({len(stab[t]['vorn'])} von 3)" for t in ("training", "test")) + " |\n")
        stabil = all(stab[t]["ueber_a0"] and stab[t]["a3_dom"] for t in stab)
        f.write("\nErgebnis: " + ("Verlegen spart und a3 bleibt dominiert in beiden Zeiträumen; stabil. "
                                  if stabil else "Die Kernaussage hält nicht in beiden Zeiträumen. ")
                + "Die Reihenfolge von a1 und a2 wechselt dagegen zwischen den Zeiträumen; die Daten trennen fest "
                  "und wöchentlich nicht (gleicher Befund wie Schritt 9).\n")
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    v = e / 1000
    ax.imshow(v.values, cmap="Blues", aspect="auto", vmin=0)
    ax.set_xticks(range(3), [f"{z}\np = {pj[z]:.2f}".replace(".", ",") for z in Z])
    ax.set_yticks(range(4), [NAMEN[a] for a in v.index])
    for i in range(4):
        for j in range(3):
            ax.text(j, i, f"{v.values[i, j]:.1f}".replace(".", ","), ha="center", va="center",
                    color="white" if v.values[i, j] > v.values.max() * 0.6 else "black")
    ax.set_title("Fest und wöchentlich fast gleich, täglich klar dahinter\n(Nettoersparnis ggü. 22 Uhr, T€ pro Jahr)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "02_ergebnismatrix.png"), dpi=150)
    print(open(pfad("ergebnisse", "matrix.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
