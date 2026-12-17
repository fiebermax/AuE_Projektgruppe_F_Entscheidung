"""Schritt 6: Alle acht Entscheidungsregeln aus Skript 310 Teil E auf die Ergebnismatrix, Kipppunkte, Wert der Information.

Paketverantwortung (Prüfung und Entscheidung): R3 Susan Jaturat. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Ungewissheit: Maximin, Maximax, Hurwicz (λ), Laplace, Savage-Niehans
Risiko:       Bayes, Hodges-Lehmann (β), μ-σ (k), σ mit den Zustandswahrscheinlichkeiten gewichtet
Kipppunkte:   λ*, β*, k* zwischen den beiden besten Aktionen (lineare Schnittpunkte, Skript Folie 79)
EVPI:         Σ p_j · max_i e_ij − max_i Σ p_j · e_ij (Skript Folie 87)
Day-Ahead-Information: Wert der Kenntnis der Nachtpreise = Stromvorteil a3 ggü. a1 ohne Bereitschaft;
              Kipppunkt: Bereitschaftsanteil, ab dem a3 a1 schlägt
Ausgabe: ergebnisse/regeln.csv, ergebnisse/regeln.md, ergebnisse/grafiken/03_hurwicz.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gemeinsam import de, params, pct, pfad  # noqa: E402  (de, pct auch für andere Schritte)

Z = ["niedrig", "mittel", "hoch"]


def regeln(e: pd.DataFrame, p: pd.Series, lam, beta, k) -> pd.DataFrame:
    mn, mx = e.min(axis=1), e.max(axis=1)
    ew = e.mul(p, axis=1).sum(axis=1)
    sd = np.sqrt(((e.sub(ew, axis=0)) ** 2).mul(p, axis=1).sum(axis=1))
    bedauern = (e.max(axis=0) - e).max(axis=1)
    return pd.DataFrame({
        "Maximin": mn, "Maximax": mx, f"Hurwicz λ={lam}": lam * mx + (1 - lam) * mn,
        "Laplace": e.mean(axis=1), "Savage-Niehans (max. Bedauern)": bedauern,
        "Bayes (Erwartungswert)": ew, f"Hodges-Lehmann β={beta}": beta * ew + (1 - beta) * mn,
        f"μ − {k}·σ": ew - k * sd, "σ": sd,
    })


def schnitt(a_y0, a_y1, b_y0, b_y1):
    """Schnittpunkt zweier Geraden y = y0 + (y1 − y0)·x auf [0, 1], sonst None."""
    d = (a_y1 - a_y0) - (b_y1 - b_y0)
    if d == 0:
        return None
    x = (b_y0 - a_y0) / d
    return x if 0 <= x <= 1 else None


def main():
    pa = params()
    r = pa["regeln"]
    e = pd.read_csv(pfad("ergebnisse", "matrix.csv"), index_col=0)[Z]
    p = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)["p"][Z]
    t = regeln(e, p, r["hurwicz_lambda"], r["hodges_lehmann_beta"], r["mu_sigma_k"])
    wahl = {c: (t[c].idxmin() if c.startswith("Savage") else t[c].idxmax()) for c in t.columns if c != "σ"}
    t.round(0).to_csv(pfad("ergebnisse", "regeln.csv"))

    mn, mx = e.min(axis=1), e.max(axis=1)
    ew = e.mul(p, axis=1).sum(axis=1)
    sd = t["σ"]
    lam_s = schnitt(mn["a1"], mx["a1"], mn["a2"], mx["a2"])
    beta_s = schnitt(mn["a1"], ew["a1"], mn["a2"], ew["a2"])
    # μ − k·σ: Schnitt in k (beliebig groß) zwischen a1 und a2
    k_s = (ew["a1"] - ew["a2"]) / (sd["a1"] - sd["a2"]) if sd["a1"] != sd["a2"] else None
    evpi = (e.max(axis=0) * p).sum() - ew.max()

    # Wert der Day-Ahead-Kenntnis (Nachtpreise vor der Planung bekannt)
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"))
    aw = aw[aw["periode"].isin(["training", "test"])]
    strom = aw.groupby("aktion")["strom_eur"].mean()
    wert_info_jahr = (strom["a1"] - strom["a3"]) * 52
    q = pa["personal"]
    bereitschaft_jahr_je_anteil = q["personen"] * q["stundensatz_eur"] * pa["aktionen"]["a3_bereitschaft_stunden"] * 365
    anteil_kipp = wert_info_jahr / bereitschaft_jahr_je_anteil

    with open(pfad("ergebnisse", "regeln.md"), "w", encoding="utf-8") as f:
        f.write("# Entscheidungsregeln (Skript 310, Teil E), Werte in € pro Jahr\n\n")
        f.write("| Regel | a0 | a1 | a2 | a3 | Wahl |\n|---|---|---|---|---|---|\n")
        for c in t.columns:
            f.write(f"| {c} | " + " | ".join(de(t.loc[a, c]) for a in e.index)
                    + f" | {wahl.get(c, '–')} |\n")
        f.write("\nZählung: " + ", ".join(f"{a}: {list(wahl.values()).count(a)}" for a in e.index) + "\n\n")
        f.write(f"Kipppunkte a1 gegen a2: Hurwicz λ* = {de(lam_s, 3)} (darunter a2, darüber a1); "
                f"Hodges-Lehmann β* = {de(beta_s, 3)} (darunter a2, darüber a1); "
                f"μ − k·σ: k* = {de(k_s, 3)} (darunter a1, darüber a2)\n\n")
        f.write(f"EVPI (Kenntnis des Preisregimes): {de(evpi)} € pro Jahr\n\n")
        f.write(f"Wert der Day-Ahead-Kenntnis (a3 statt a1, nur Strom): {de(wert_info_jahr)} € pro Jahr; "
                f"a3 lohnt erst, wenn die Bereitschaft weniger als {de(anteil_kipp * 100, 1)} % des Stundensatzes "
                f"je Stunde kostet (angesetzt: {de(pa['aktionen']['a3_bereitschaft_anteil'] * 100, 1)} %)\n")

    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = np.linspace(0, 1, 101)
    farben = {"a0": "#9e9e9e", "a1": "#1f5fbf", "a2": "#e07b00", "a3": "#7a3fa0"}
    namen = {"a0": "a0 22 Uhr", "a1": "a1 fest 3 Uhr", "a2": "a2 wöchentlich", "a3": "a3 täglich"}
    for a in e.index:
        ax.plot(x, (mn[a] + (mx[a] - mn[a]) * x) / 1000, color=farben[a], lw=2, label=namen[a])
    if lam_s is not None:
        ax.axvline(lam_s, color="black", ls="--", lw=1)
        ax.text(lam_s + 0.01, ax.get_ylim()[1] * 0.08, f"λ* = {lam_s:.2f}".replace(".", ","), fontsize=9)
    ax.set_xlabel("Optimismusparameter λ")
    ax.set_ylabel("Hurwicz-Wert, T€ pro Jahr")
    ax.set_title("Fest und wöchentlich liegen bei jedem λ fast gleichauf – a0 und a3 nie vorn", fontsize=10.5)
    ax.legend(loc="upper left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "03_hurwicz.png"), dpi=150)
    print(open(pfad("ergebnisse", "regeln.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
