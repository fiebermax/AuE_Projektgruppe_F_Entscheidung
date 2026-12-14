"""Schritt 3: Wochen bilden, Preisregime (Umweltzustände) aus der Nachtspreizung ableiten.

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Merkmal (eigene Konstruktion, K3): Wochenspreizung = Ø über 7 Nächte (Mo–So) von
    [Preis 22–24 Uhr − Preis des günstigsten 2-h-Blocks derselben Nacht] in €/MWh.
Sie misst, wie viel eine Verschiebung in dieser Woche überhaupt bringen KANN (Obergrenze).
Zustände: niedrig / mittel / hoch nach den Terzilen der Trainingswochen 2023–2024.
2022 wird nicht gelöscht: Es wird mit denselben Grenzen eingeordnet und zeigt, wie ein Extremjahr aussieht.
Wahrscheinlichkeiten: relative Häufigkeiten je Zeitraum; Holdout-Vergleich Training gegen Test (K6).

Ausgabe: data/processed/wochen.csv, ergebnisse/zustaende.md, ergebnisse/grafiken/01_spreizung_regime.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from gemeinsam import de, params, pfad  # noqa: E402

ZUSTAENDE = ["niedrig", "mittel", "hoch"]


def periode(datum, p):
    for name in ("stresstest", "training", "test"):
        von, bis = (pd.Timestamp(x) for x in p["zeitraeume"][name])
        if von <= datum <= bis:
            return name
    return None


def wochen(m: pd.DataFrame, p: dict) -> pd.DataFrame:
    m = m.copy()
    m["nacht"] = pd.to_datetime(m["nacht"])
    m["woche"] = m["nacht"] - pd.to_timedelta(m["nacht"].dt.weekday, unit="D")
    w = m.groupby("woche").agg(naechte=("nacht", "size"),
                               spreizung_eur_mwh=("spreizung_eur_mwh", "mean"),
                               letzte_nacht=("nacht", "max")).reset_index()
    w = w[w["naechte"] == 7].copy()                      # nur volle Wochen
    w["periode"] = [periode(a, p) if periode(a, p) == periode(b, p) else None
                    for a, b in zip(w["woche"], w["letzte_nacht"])]
    return w[w["periode"].notna()].drop(columns="letzte_nacht").reset_index(drop=True)


def zustaende(w: pd.DataFrame) -> tuple:
    """Zustand je Woche nach den Terzilen der Trainingswochen; gibt (Wochen, Grenze 1, Grenze 2) zurück."""
    w = w.copy()
    train = w[w["periode"] == "training"]["spreizung_eur_mwh"]
    g1, g2 = np.quantile(train, [1 / 3, 2 / 3])
    w["zustand"] = pd.cut(w["spreizung_eur_mwh"], [-np.inf, g1, g2, np.inf], labels=ZUSTAENDE).astype(str)
    return w, g1, g2


def main():
    p = params()
    m = pd.read_csv(pfad("data", "processed", "nacht_merkmale.csv"))
    w, g1, g2 = zustaende(wochen(m, p))
    train = w[w["periode"] == "training"]["spreizung_eur_mwh"]
    w.to_csv(pfad("data", "processed", "wochen.csv"), index=False)

    haeuf = (w.groupby(["periode", "zustand"]).size().unstack(fill_value=0)
             .reindex(columns=ZUSTAENDE, fill_value=0).reindex(["stresstest", "training", "test"]))
    anteil = haeuf.div(haeuf.sum(axis=1), axis=0)
    # Holdout-Test: Verteilen sich die Testwochen wie die Trainingswochen? (Chi²-Anpassungstest gegen 1/3)
    chi = stats.chisquare(haeuf.loc["test"].values)

    with open(pfad("ergebnisse", "zustaende.md"), "w", encoding="utf-8") as f:
        f.write("# Zustände: Preisregime nach Wochenspreizung\n\n")
        f.write(f"Grenzen (Terzile Training 2023–2024, {len(train)} Wochen): "
                f"niedrig < {de(g1, 2)} ≤ mittel < {de(g2, 2)} ≤ hoch (€/MWh)\n\n")
        f.write("| Zeitraum | Wochen | niedrig | mittel | hoch | Ø Spreizung €/MWh | Median |\n|---|---|---|---|---|---|---|\n")
        for per in haeuf.index:
            sp = w[w["periode"] == per]["spreizung_eur_mwh"]
            f.write(f"| {per} | {int(haeuf.loc[per].sum())} | "
                    + " | ".join(f"{int(haeuf.loc[per, z])} ({anteil.loc[per, z] * 100:.0f} %)" for z in ZUSTAENDE)
                    + f" | {de(sp.mean(), 2)} | {de(sp.median(), 2)} |\n")
        f.write(f"\nHoldout: χ²-Anpassungstest der Testwochen gegen die Terzile des Trainings (je 1/3): "
                f"χ² = {de(chi.statistic, 2)}, p = {de(chi.pvalue, 2)}. (Der Homogenitätstest Training gegen Test in "
                "methode.md B2 prüft dieselbe Frage mit der Kontingenztafel und kommt zum selben Schluss.)\n")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    farben = {"stresstest": "#b0b0b0", "training": "#1f5fbf", "test": "#e07b00"}
    bins = np.arange(0, w["spreizung_eur_mwh"].max() + 5, 5)
    for per in ["training", "test", "stresstest"]:
        ax.hist(w[w["periode"] == per]["spreizung_eur_mwh"], bins=bins, alpha=0.55,
                label={"training": "Training 2023–24", "test": "Test 2025–10/2026", "stresstest": "2022 (Krise)"}[per],
                color=farben[per])
    for g in (g1, g2):
        ax.axvline(g, color="black", lw=1, ls="--")
    ax.set_xlabel("Wochenspreizung: Preis 22–24 Uhr minus günstigster 2-h-Block, Ø €/MWh")
    ax.set_ylabel("Anzahl Wochen")
    ax.set_title("Testwochen verteilen sich wie das Training – 2022 liegt fast nur im Regime „hoch“", fontsize=11)
    ax.legend()
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "01_spreizung_regime.png"), dpi=150)
    print(open(pfad("ergebnisse", "zustaende.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
