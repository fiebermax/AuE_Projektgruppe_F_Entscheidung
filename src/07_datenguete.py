"""Schritt 7 (K2): Reicht die Datenmenge, und kippt die Empfehlung, wenn die Daten ungenau sind?

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber; Mitwirkung R3 Susan Jaturat (Matrix und Regeln je Störszenario). Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

A. Mindestbedarf: Wie viele Wochen braucht man, um (1) die Ersparnis a1 ggü. a0 auf ±10 % und
   (2) den Unterschied a2 − a1 überhaupt zu erkennen? Wochen sind autokorreliert, darum zählt die
   effektive Wochenzahl n_eff = n · (1 − ρ) / (1 + ρ) (ρ = Autokorrelation 1. Ordnung).
B. Sensitivität des Ergebnisses zur Datenungenauigkeit: Die ganze Kette 02 → 06 läuft erneut mit
   gestörten Daten (Preisrauschen, falsche Strommenge, andere Reinigungsdauer, fehlende Nächte).
   Geprüft wird die Kernaussage: „a1 oder a2 ist nach Bayes am besten, beide schlagen a0, a3 liegt dahinter.“
Ausgabe: ergebnisse/datenguete.md, ergebnisse/datenguete_szenarien.csv,
         ergebnisse/grafiken/04_robustheit.png, ergebnisse/grafiken/05_mindestbedarf.png
"""
import importlib
import time

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gemeinsam import params, pfad  # noqa: E402

n02 = importlib.import_module("02_naechte")
n03 = importlib.import_module("03_zustaende")
n04 = importlib.import_module("04_aktionen")
n05 = importlib.import_module("05_matrix")
n06 = importlib.import_module("06_regeln")
de, pct = n06.de, n06.pct
Z = ["niedrig", "mittel", "hoch"]
FARBE = {"a1": "#257de0", "a2": "#f47230", "a3": "#00b894"}   # gleiche Farbe je Aktion in allen Grafiken
NAME = {"a1": "a1 feste Uhrzeit", "a2": "a2 Wochenplanung", "a3": "a3 Tagesplanung"}
WIEDERHOLUNGEN = 40


# ---------- gemeinsame Kette mit veränderbaren Daten ----------

def vorbereiten(p):
    preise = pd.read_csv(pfad("data", "processed", "preise.csv"), parse_dates=["ts_utc"])
    preise = preise.sort_values("ts_utc").reset_index(drop=True)
    return preise


def bloecke(preise, p):
    """Blocktabelle (Nacht, Start) mit den Zeilennummern der Blockstunden in preise, damit gestörte Preise
    ohne die langsame Schleife aus 02 in Kosten umgerechnet werden können."""
    n = n02.naechte(preise, p)
    n["nacht"] = pd.to_datetime(n["nacht"])
    pos = pd.Series(np.arange(len(preise)), index=preise["ts_utc"])
    i0 = pos.reindex(n["start_utc"]).to_numpy()
    idx = np.stack([i0 + k for k in range(p["reinigung"]["dauer_h"])], axis=1)
    n["personal_eur"] = n04.personalkosten(n["start_utc"], p)
    return n.reset_index(drop=True), idx


def kette(n_basis, idx, preis, p, strom_faktor=1.0, ohne_naechte=None):
    """Kette 02 (Kosten) → 03 (Zustände) → 04 (Aktionen) → 05 (Matrix) → 06 (Regeln) auf gestörten Daten."""
    r = p["reinigung"]
    n = n_basis.copy()
    n["kosten_eur"] = (r["leistung_mw"] * r["spot_anteil_nacht"] * strom_faktor * preis[idx].sum(axis=1)).round(4)  # wie 02
    if ohne_naechte is not None:
        n = n[~n["nacht"].isin(ohne_naechte)].reset_index(drop=True)
    m = n02.merkmale(n, p)
    w, _, _ = n03.zustaende(n03.wochen(m, p))
    _, aw, fest = n04.aktionen(n, w, p)
    e, pj, _ = n05.matrix(aw, ["training", "test"])
    rp = p["regeln"]
    t = n06.regeln(e, pj, rp["hurwicz_lambda"], rp["hodges_lehmann_beta"], rp["mu_sigma_k"])
    wahl = [t[c].idxmin() if c.startswith("Savage") else t[c].idxmax() for c in t.columns if c != "σ"]
    ew = t["Bayes (Erwartungswert)"]
    return {"ew_a1": ew["a1"], "ew_a2": ew["a2"], "ew_a3": ew["a3"], "fest": fest,
            "siege_a1": wahl.count("a1"), "siege_a2": wahl.count("a2"), "siege_a3": wahl.count("a3"),
            "kern_haelt": bool(ew[["a1", "a2"]].max() == ew.max() and min(ew["a1"], ew["a2"]) > 0
                               and ew["a3"] < ew[["a1", "a2"]].max()),
            "a1_vor_a2": bool(ew["a1"] > ew["a2"]),
            "wochen": aw[aw["periode"].isin(["training", "test"])]["woche"].nunique()}


# ---------- A. Mindestbedarf ----------

def rho1(x):
    x = np.asarray(x, float) - np.mean(x)
    return float(np.sum(x[1:] * x[:-1]) / np.sum(x * x))


def mindestbedarf():
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"), parse_dates=["woche"])
    aw = aw[aw["periode"].isin(["training", "test"])]
    s = aw.pivot(index="woche", columns="aktion", values="ersparnis_eur").sort_index()
    zust = aw[aw["aktion"] == "a0"].set_index("woche")["zustand"].reindex(s.index)
    zeilen = []
    for name, x, ziel in [("Ersparnis a1 ggü. a0 je Woche", s["a1"], "von 0 unterscheidbar"),
                          ("Ersparnis a1 ggü. a0 je Woche", s["a1"], "±10 % genau"),
                          ("Unterschied a2 − a1 je Woche", s["a2"] - s["a1"], "von 0 unterscheidbar")]:
        n, mw, sd, r = len(x), x.mean(), x.std(ddof=1), rho1(x)
        n_eff = n * (1 - r) / (1 + r)
        halb = 1.96 * sd / np.sqrt(n_eff)
        if ziel.startswith("±"):
            n_noetig = (1.96 * sd / (0.10 * abs(mw))) ** 2
        else:                                   # 5 % Signifikanz, 80 % Power, gepaart
            n_noetig = ((1.96 + 0.84) * sd / abs(mw)) ** 2
        zeilen.append({"groesse": name, "ziel": ziel, "n": n, "rho": r, "n_eff": n_eff, "mittel": mw, "sd": sd,
                       "ki_halb": halb, "n_eff_noetig": n_noetig, "reicht": n_eff >= n_noetig})
    # je Zustand: Genauigkeit der Matrixzellen von a1 (Kern der Empfehlung)
    zellen = []
    for z in Z:
        x = s.loc[zust == z, "a1"]
        r = rho1(x)
        n_eff = len(x) * (1 - r) / (1 + r) if r > 0 else len(x)
        zellen.append({"zustand": z, "n": len(x), "n_eff": n_eff, "mittel_jahr": x.mean() * 52,
                       "ki_halb_jahr": 1.96 * x.std(ddof=1) / np.sqrt(n_eff) * 52,
                       "n_eff_noetig": (1.96 * x.std(ddof=1) / (0.10 * abs(x.mean()))) ** 2})
    return pd.DataFrame(zeilen), pd.DataFrame(zellen), s


# ---------- B. Sensitivität ----------

def sensitivitaet(p):
    rng = np.random.default_rng(p["seed"])
    preise = vorbereiten(p)
    preis = preise["preis_eur_mwh"].to_numpy()
    n2, idx2 = bloecke(preise, p)
    zeilen = []

    def merke(gruppe, szenario, wdh, res):
        zeilen.append({"gruppe": gruppe, "szenario": szenario, "wdh": wdh, **res})

    basis = kette(n2, idx2, preis, p)
    merke("Basis", "Basis (Daten wie geliefert)", 0, basis)
    # 1 Preisrauschen: jede Stunde unabhängig gestört, σ in €/MWh
    for sigma in (2, 5, 10, 15, 20):
        for w in range(WIEDERHOLUNGEN):
            merke("Preisrauschen", f"σ = {sigma} €/MWh", w,
                  kette(n2, idx2, preis + rng.normal(0, sigma, len(preis)), p))
    # 2 Strommenge: Leistung 4 MW und Spot-Anteil 100 % sind Auskunft, nicht gemessen
    for f in (0.5, 0.75, 1.25):
        merke("Strommenge", f"Strommenge × {de(f, 2)}", 0, kette(n2, idx2, preis, p, strom_faktor=f))
    # 3 Reinigungsdauer: 1 h oder 3 h statt 2 h (eigene Blocktabelle)
    for d in (1, 3):
        q = {**p, "reinigung": {**p["reinigung"], "dauer_h": d}}
        nd, idxd = bloecke(preise, q)
        merke("Reinigungsdauer", f"Dauer {d} h statt 2 h", 0, kette(nd, idxd, preis, q))
    # 4 fehlende Nächte: zufällig gelöschte Nächte (ganze Wochen fallen weg, a2 sieht weniger Geschichte)
    naechte = n2["nacht"].unique()
    for anteil in (0.10, 0.25):
        for w in range(WIEDERHOLUNGEN):
            weg = rng.choice(naechte, int(anteil * len(naechte)), replace=False)
            merke("Fehlende Nächte", f"{pct(anteil)} der Nächte fehlen", w, kette(n2, idx2, preis, p, ohne_naechte=weg))
    return pd.DataFrame(zeilen)


# ---------- Ausgabe ----------

def _achsen_de(ax, x=True, y=True):
    fmt = matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0) if abs(v - round(v)) < 1e-9 else de(v, 1))
    if x:
        ax.xaxis.set_major_formatter(fmt)
    if y:
        ax.yaxis.set_major_formatter(fmt)
    ax.grid(color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def grafik_robustheit(t):
    reihen = list(t.groupby(["gruppe", "szenario"], sort=False))
    fig, ax = plt.subplots(figsize=(9.5, 6.8))
    y = np.arange(len(reihen))[::-1]
    for k, a in enumerate(["a1", "a2", "a3"]):
        off = (1 - k) * 0.22
        for yi, ((g, s), d) in zip(y, reihen):
            v = d[f"ew_{a}"] / 1000
            lo, mi, hi = v.quantile(0.025), v.median(), v.quantile(0.975)
            if hi > lo:
                ax.plot([lo, hi], [yi + off] * 2, color=FARBE[a], lw=2, solid_capstyle="round")
            ax.plot(mi, yi + off, "o", ms=6, color=FARBE[a], mec="white", mew=1,
                    label=NAME[a] if yi == y[0] else None)
    # Trennlinien zwischen den Gruppen
    gruppen = [g for (g, _), _ in reihen]
    for i in range(1, len(gruppen)):
        if gruppen[i] != gruppen[i - 1]:
            ax.axhline(y[i] + 0.5, color="#cccccc", lw=0.8)
    ax.axvline(0, color="#666666", lw=1)
    ax.set_yticks(y, [s for (_, s), _ in reihen], fontsize=9)
    ax.set_xlabel("Erwartete Nettoersparnis ggü. 22 Uhr (Bayes), T€ pro Jahr · Linie = mittlere 95 % der Wiederholungen")
    _achsen_de(ax, y=False)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=9)
    kipp = t[(t["gruppe"] == "Preisrauschen") & ~t["kern_haelt"]]["szenario"]
    unter = (f"a3 holt erst bei grobem Rauschen ({kipp.iloc[0]}) scheinbar auf" if len(kipp)
             else "a3 bleibt in jedem Szenario dahinter")
    fig.suptitle("Verlegen lohnt in jedem Szenario, a1 und a2 liegen gleichauf\n" + unter,
                 fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "04_robustheit.png"), dpi=150)
    plt.close(fig)


def grafik_mindestbedarf(mb):
    """Links: 95-%-Unsicherheit der Ersparnis a1 gegen das Ziel ±10 %.
    Rechts: kleinster nachweisbarer Unterschied a2 − a1 (5 % Signifikanz, 80 % Power) gegen den gemessenen."""
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    wochen = np.arange(10, 3001)
    for ax, (_, r), faktor, ylab in zip(
            axes, mb.iloc[1:].iterrows(), (1.96, 1.96 + 0.84),
            ("95-%-Unsicherheit ±, T€ pro Jahr", "kleinster nachweisbarer Unterschied, T€ pro Jahr")):
        kurve = faktor * r["sd"] / np.sqrt(wochen) * 52 / 1000
        ax.plot(wochen, kurve, color="#257de0", lw=2)
        ziel = (0.10 * abs(r["mittel"]) if r["ziel"].startswith("±") else abs(r["mittel"])) * 52 / 1000
        ziel_text = ("Ziel ±10 % der Ersparnis" if r["ziel"].startswith("±")
                     else f"gemessener Unterschied {de(abs(r['mittel']) * 52 / 1000, 2)} T€")
        ax.axhline(ziel, color="#191919", lw=1, ls="--")
        rechts = r["ziel"].startswith("±")
        ax.text(wochen[-1] if rechts else wochen[0] * 1.1, ziel * 1.06, ziel_text, ha="right" if rechts else "left",
                va="bottom", fontsize=8.5, color="#191919")
        ax.axvline(r["n_eff"], color="#f47230", lw=2)
        ax.text(r["n_eff"] * 0.92, kurve.max() * 0.95, f"vorhanden: {de(r['n_eff'])}\neffektive Wochen",
                fontsize=8.5, va="top", ha="right", color="#191919")
        ax.axvline(r["n_eff_noetig"], color="#191919", lw=1, ls=":")
        ax.text(r["n_eff_noetig"] * 1.08, kurve.max() * 0.45, f"nötig: {de(r['n_eff_noetig'])}",
                fontsize=8.5, ha="left", color="#191919")
        ax.set_xscale("log")
        ax.set_xlabel("unabhängige Wochen (log)")
        ax.set_ylabel(ylab, fontsize=9)
        ax.set_title(r["groesse"].replace(" je Woche", ""), fontsize=10, loc="left")
        _achsen_de(ax)
    fig.suptitle("Die Daten reichen für „verlegen ja/nein“, nicht für „a1 oder a2“", fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "05_mindestbedarf.png"), dpi=150)
    plt.close(fig)


def bericht(mb, zellen, t, sek):
    zus = (t.groupby(["gruppe", "szenario"], sort=False)
           .agg(laeufe=("wdh", "size"), kern=("kern_haelt", "mean"), a1_vor_a2=("a1_vor_a2", "mean"),
                ew_a1=("ew_a1", "median"), ew_a2=("ew_a2", "median"), ew_a3=("ew_a3", "median"),
                ew_a1_min=("ew_a1", "min"), fest=("fest", lambda x: "/".join(map(str, sorted(set(x))))),
                wochen=("wochen", "median")).reset_index())
    b = zus.iloc[0]
    with open(pfad("ergebnisse", "datenguete.md"), "w", encoding="utf-8") as f:
        f.write("# Datengüte (K2): Mindestbedarf und Sensitivität des Ergebnisses zur Datenungenauigkeit\n\n")
        f.write("## A. Reicht die Datenmenge?\n\n")
        f.write("Wochen sind nicht unabhängig (Preisphasen dauern mehrere Wochen). Gezählt wird darum die "
                "effektive Wochenzahl n_eff = n·(1−ρ)/(1+ρ).\n\n")
        f.write("| Größe | Ziel | Wochen n | ρ | n_eff | Mittel € je Woche | 95-%-Unsicherheit ± € je Woche "
                "| nötig n_eff | reicht? |\n|---|---|---|---|---|---|---|---|---|\n")
        for _, r in mb.iterrows():
            f.write(f"| {r['groesse']} | {r['ziel']} | {r['n']} | {de(r['rho'], 2)} | {de(r['n_eff'])} | "
                    f"{de(r['mittel'])} | {de(r['ki_halb'])} | {de(r['n_eff_noetig'])} | "
                    f"{'ja' if r['reicht'] else '**nein**'} |\n")
        f.write("\nGenauigkeit der Matrixzellen von a1 (Kern der Empfehlung), € pro Jahr:\n\n"
                "| Zustand | Wochen | n_eff | Mittel | 95-%-Unsicherheit ± | nötig n_eff für ±10 % | reicht? |\n"
                "|---|---|---|---|---|---|---|\n")
        for _, r in zellen.iterrows():
            f.write(f"| {r['zustand']} | {r['n']} | {de(r['n_eff'])} | {de(r['mittel_jahr'])} | "
                    f"{de(r['ki_halb_jahr'])} | {de(np.ceil(r['n_eff_noetig']))} | "
                    f"{'ja' if r['n_eff'] >= r['n_eff_noetig'] else '**nein**'} |\n")
        f.write(f"\nMindestbedarf je Zelle (R3): so viele effektive Wochen, dass jede Zelle von a1 auf ±10 % ihres "
                f"Mittels genau ist. Nötig sind höchstens {de(np.ceil(zellen['n_eff_noetig'].max()))} effektive "
                f"Wochen, vorhanden mindestens {de(zellen['n_eff'].min())}.\n")
        a, g, d = mb.iloc[0], mb.iloc[1], mb.iloc[2]
        f.write(f"\n**Lesart:** Für „verlegen ja/nein“ reichen die Daten deutlich ({de(a['n_eff'])} effektive Wochen, "
                f"nötig {de(a['n_eff_noetig'])}). Für die Wirtschaftlichkeit ist die Ersparnis auf "
                f"± {de(100 * g['ki_halb'] / g['mittel'], 1)} % genau (Ziel ±10 % bräuchte {de(g['n_eff_noetig'])} "
                f"effektive Wochen; Normalnäherung mit effektiver Stichprobe); die Wirtschaftlichkeit (K7) rechnet darum mit Spannen statt Punktwerten. Der Unterschied a2 − a1 ({de(d['mittel'])} € je Woche, "
                f"± {de(d['ki_halb'])}) ist mit diesen Daten **nicht** von 0 zu unterscheiden; dafür bräuchte es "
                f"rund {de(d['n_eff_noetig'])} effektive Wochen. Die Matrix wird darum in Folien und Grafiken auf 0,1 T€ gerundet "
                "gezeigt (die Tabellen behalten ganze Euro nur zum Nachrechnen), und a1 und a2 gelten beim Erwartungswert als gleichwertig (keine Scheingenauigkeit). "
                "Zwischen ihnen entscheiden Risiko, Aufwand und weitere Ziele.\n\n")
        f.write("## B. Kippt die Empfehlung bei ungenauen Daten?\n\n")
        f.write("Kernaussage geprüft: *a1 oder a2 ist nach Bayes am besten, beide sparen ggü. a0, a3 liegt dahinter.* "
                f"Jedes Szenario rechnet die ganze Kette 02 → 06 neu (Zustandsgrenzen, feste Uhrzeit, Wochenplan, "
                f"Matrix, Regeln). Zufallsszenarien: {WIEDERHOLUNGEN} Wiederholungen, Seed {params()['seed']}.\n\n")
        f.write("| Gruppe | Szenario | Läufe | Kern hält | a1 vor a2 | Bayes a1 T€/a | Bayes a2 T€/a | Bayes a3 T€/a "
                "| a1 schlechtester Lauf T€/a | feste Uhrzeit | Wochen |\n|---|---|---|---|---|---|---|---|---|---|---|\n")
        for _, r in zus.iterrows():
            f.write(f"| {r['gruppe']} | {r['szenario']} | {r['laeufe']} | {pct(r['kern'])} | {pct(r['a1_vor_a2'])} | "
                    f"{de(r['ew_a1'] / 1000, 1)} | {de(r['ew_a2'] / 1000, 1)} | {de(r['ew_a3'] / 1000, 1)} | "
                    f"{de(r['ew_a1_min'] / 1000, 1)} | {r['fest']} Uhr | {de(r['wochen'])} |\n")
        f.write("\nWarum diese Störungen: Day-Ahead-Preise sind Auktionsergebnisse ohne Messfehler; ungenau sind "
                "(1) die Stundenwerte seit 01.10.2025, die SMARD aus Viertelstundenpreisen mittelt, (2) die "
                "Auskunft 4 MW und 100 % Spot (nicht gemessen), (3) die Reinigungsdauer, (4) Datenlücken bei "
                "künftigen Abrufen. Das Preisrauschen bis σ = 20 €/MWh je Stunde ist ein bewusst grober Test: "
                "Die mittlere Wochenspreizung, also das ganze Sparpotenzial, liegt in derselben Größenordnung.\n\n")
        rausch = zus[zus["gruppe"] == "Preisrauschen"]
        kipp = rausch[rausch["kern"] < 1]
        sicher = rausch[rausch["kern"] == 1]
        if len(kipp):
            f.write(f"**Kippbedingung Datenfehler:** Die Kernaussage hält in allen Läufen bis {sicher['szenario'].iloc[-1]} "
                    f"und kippt erstmals bei {kipp['szenario'].iloc[0]} (hält dort in {pct(kipp['kern'].iloc[0])} der Läufe). "
                    "Sie kippt nicht, weil a1 oder a2 schlechter würden, sondern weil a3 scheinbar besser wird: "
                    "Die Tagesplanung wählt jede Nacht den günstigsten Block und greift damit gezielt die zufällig "
                    "nach unten verrauschten Stunden ab (Auswahlverzerrung). Grobes Rauschen erzeugt also "
                    "Scheinflexibilität. SMARD liefert Preise auf 0,01 €/MWh genau, und für ganze Stundenblöcke ist "
                    "das Stundenmittel der Viertelstundenpreise exakt dieselbe Energierechnung "
                    "(4 MW × ¼ h × Σ Viertelstundenpreise = 4 MW × 1 h × Σ Stundenmittel). Ein Fehler dieser Größe "
                    "ist in den Daten darum nicht plausibel.\n\n")
        else:
            f.write("**Kippbedingung Datenfehler:** In keinem getesteten Rauschniveau kippt die Kernaussage.\n\n")
        f.write("Fehlende Nächte: Eine Woche zählt nur vollständig. Bei 25 % fehlenden Nächten bleiben im Median "
                f"nur {de(zus[zus['szenario'].str.startswith('25')]['wochen'].iloc[0])} auswertbare Wochen, und die "
                "Kernaussage hält trotzdem in jedem Lauf. Das stützt Teil A: Für „verlegen ja/nein“ reichen schon "
                "wenige Dutzend Wochen.\n\n")
        f.write(f"Basis zur Kontrolle (muss der Matrix aus Schritt 5 entsprechen): Bayes a1 {de(b['ew_a1'])} €, "
                f"a2 {de(b['ew_a2'])} €, a3 {de(b['ew_a3'])} € pro Jahr.\n")
    print(f"07_datenguete: Laufzeit {de(sek)} s")
    return zus


def main():
    p = params()
    t0 = time.time()
    mb, zellen, _ = mindestbedarf()
    t = sensitivitaet(p)
    t.to_csv(pfad("ergebnisse", "datenguete_szenarien.csv"), index=False)
    grafik_mindestbedarf(mb)
    grafik_robustheit(t)
    bericht(mb, zellen, t, time.time() - t0)
    print(open(pfad("ergebnisse", "datenguete.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
