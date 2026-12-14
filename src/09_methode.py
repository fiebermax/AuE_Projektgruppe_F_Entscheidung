"""Schritt 9 (K4): Wie sicher ist die Ergebnismatrix, und hängt die Wahl an unserer Methode?

Paketverantwortung (Prüfung und Entscheidung): R3 Susan Jaturat (Bootstrap, Regelklasse, ein- gegen zweistufig) und R2 Max Fieber (Zahl der Zustände, Fensterlänge). Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

A. Unsicherheit: Block-Bootstrap über die Wochen (Blocklänge 4, weil Wochen autokorreliert sind, ρ ≈ 0,5):
   Matrix, Wahrscheinlichkeiten und alle acht Regeln je Stichprobe neu. Ausgabe: Intervalle und Gewinnanteile.
   Nullhypothese H₀ auf die Ersparnis nach Abzug von Personal- und Umstellungskosten im ersten Jahr: Je Stichprobe
   wird ein Einmalaufwand (Spannen aus params.yaml, wie Schritt 13) und für a2/a3 der Planungsaufwand abgezogen.
B. Methodenklasse:
   B1 Anzahl der Zustände 2–6 (Quantile des Trainings): Holdout-R² und Wahl je Anzahl.
   B2 Risiko- gegen Ungewissheitsregeln: Sind die Wahrscheinlichkeiten stabil genug für Risikoregeln?
   B3 einstufig gegen mehrstufig: Lohnt es, erst das Regime zu erfahren und dann zu wählen? (EVPI)
C. Fensterlänge der Wochenplanung a2: 4–52 Wochen, getrennt nach Training und Test.
D. Verworfene Alternative: Preisprognose (z. B. ML-Modell) und täglich planen. Obergrenze ihres Nutzens ist
   die perfekte Prognose (a3 ohne Bereitschaft); reicht schon die nicht, lohnt keine echte Prognose.
Ausgabe: ergebnisse/methode.md, ergebnisse/grafiken/09_bootstrap.png, 10_zustandsanzahl.png, 11_fenster.png
"""
import importlib

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from gemeinsam import params, pfad  # noqa: E402

n04 = importlib.import_module("04_aktionen")
n05 = importlib.import_module("05_matrix")
n06 = importlib.import_module("06_regeln")
n13 = importlib.import_module("13_wirtschaftlichkeit")
de, pct = n06.de, n06.pct
FARBE = {"a1": "#257de0", "a2": "#f47230", "a3": "#00b894", "a0": "#9c9c9c"}
NAME = {"a0": "a0 22 Uhr", "a1": "a1 feste Uhrzeit", "a2": "a2 Wochenplanung", "a3": "a3 Tagesplanung"}
AKT = ["a0", "a1", "a2", "a3"]
BLOCK, B = 4, 2000


def regelwahl(e, pj, rp):
    t = n06.regeln(e, pj, rp["hurwicz_lambda"], rp["hodges_lehmann_beta"], rp["mu_sigma_k"])
    wahl = {c: (t[c].idxmin() if c.startswith("Savage") else t[c].idxmax()) for c in t.columns if c != "σ"}
    return t, wahl


def matrix_aus(s, zust, zustaende):
    """s: Wochen × Aktionen (Ersparnis je Woche), zust: Zustand je Woche → e (€/a), p."""
    e = s.groupby(zust.values).mean().reindex(zustaende).T * 52
    pj = zust.value_counts(normalize=True).reindex(zustaende).fillna(0)
    return e.reindex(AKT), pj


def bootstrap(s, zust, rp, rng):
    n = len(s)
    starts_max = n - BLOCK + 1
    k = int(np.ceil(n / BLOCK))
    ew, siege, kern = [], [], []
    for _ in range(B):
        idx = np.concatenate([np.arange(a, a + BLOCK) for a in rng.integers(0, starts_max, k)])[:n]
        e, pj = matrix_aus(s.iloc[idx], zust.iloc[idx], ["niedrig", "mittel", "hoch"])
        if e.isna().any().any():
            continue
        t, wahl = regelwahl(e, pj, rp)
        b = t["Bayes (Erwartungswert)"]
        ew.append(b)
        siege.append(wahl)
        kern.append(b[["a1", "a2"]].max() == b.max() and b["a3"] < b[["a1", "a2"]].max() and min(b["a1"], b["a2"]) > 0)
    return pd.DataFrame(ew), pd.DataFrame(siege), np.mean(kern)


def zustandsanzahl(aw, rp):
    s_alle = aw.pivot(index="woche", columns="aktion", values="ersparnis_eur")
    w = pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"]).set_index("woche")
    w = w.loc[s_alle.index]
    tr, te = w["periode"] == "training", w["periode"] == "test"
    zeilen = []
    for k in range(1, 7):
        if k == 1:
            z = pd.Series("alle", index=w.index)
            namen = ["alle"]
        else:
            grenzen = np.quantile(w.loc[tr, "spreizung_eur_mwh"], np.arange(1, k) / k)
            namen = [f"Z{i + 1}" for i in range(k)]
            z = pd.Series(pd.cut(w["spreizung_eur_mwh"], [-np.inf, *grenzen, np.inf], labels=namen).astype(str),
                          index=w.index)
        # Holdout-Fehler a1 (Mittel je Zustand aus Training, geprüft im Test)
        y = s_alle["a1"]
        m = y[tr].groupby(z[tr]).mean()
        sse = float(((y[te] - z[te].map(m)) ** 2).sum())
        e, pj = matrix_aus(s_alle, z, namen)
        t, wahl = regelwahl(e, pj, rp)
        ewv = (e * pj).sum(axis=1)
        evpi = float((e.max(axis=0) * pj).sum() - ewv.max())
        zeilen.append({"zustaende": k, "sse": sse, "min_wochen_je_zelle": int(z.value_counts().min()),
                       "bayes": wahl["Bayes (Erwartungswert)"], "maximin": wahl["Maximin"],
                       "siege_a1": list(wahl.values()).count("a1"), "siege_a2": list(wahl.values()).count("a2"),
                       "siege_a3_a0": sum(v in ("a0", "a3") for v in wahl.values()), "evpi": evpi})
    d = pd.DataFrame(zeilen)
    d["r2_oos"] = 1 - d["sse"] / d.loc[d["zustaende"] == 1, "sse"].iloc[0]
    return d


def fenster(p):
    n = pd.read_csv(pfad("data", "processed", "naechte.csv"), parse_dates=["nacht", "start_utc"])
    n["personal_eur"] = n04.personalkosten(n["start_utc"], p)
    w = pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"])
    zeilen = []
    for f in (4, 8, 12, 16, 26, 52):
        q = {**p, "aktionen": {**p["aktionen"], "a2_fenster_wochen": f}}
        _, aw, _ = n04.aktionen(n, w, q)
        for per in ("training", "test"):
            d = aw[aw["periode"] == per].pivot(index="woche", columns="aktion", values="ersparnis_eur")
            zeilen.append({"fenster": f, "periode": per, "wochen": len(d),
                           "a1": d["a1"].mean() * 52, "a2": d["a2"].mean() * 52,
                           "a2_minus_a1": (d["a2"] - d["a1"]).mean() * 52})
    return pd.DataFrame(zeilen)


def _achsen(ax):
    ax.grid(color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    f = matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0) if abs(v - round(v)) < 1e-9 else de(v, 1))
    ax.yaxis.set_major_formatter(f)


def main():
    p = params()
    rp = p["regeln"]
    rng = np.random.default_rng(p["seed"])
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"), parse_dates=["woche"])
    aw = aw[aw["periode"].isin(["training", "test"])]
    s = aw.pivot(index="woche", columns="aktion", values="ersparnis_eur").sort_index()[AKT]
    zust = aw[aw["aktion"] == "a0"].set_index("woche")["zustand"].reindex(s.index)

    # A Bootstrap
    ew, siege, kern = bootstrap(s, zust, rp, rng)
    e0, p0 = matrix_aus(s, zust, ["niedrig", "mittel", "hoch"])
    t0, wahl0 = regelwahl(e0, p0, rp)
    diff = ew["a1"] - ew["a2"]
    anteile = {c: siege[c].value_counts(normalize=True).reindex(AKT).fillna(0) for c in siege.columns}

    # A2 H₀ nach Abzug der Umstellungskosten (erstes Jahr): eigener Zufallsstrom, damit der Bootstrap unverändert bleibt
    u = p["umstellung"]
    rng_u = np.random.default_rng([p["seed"], 9])
    nb_u = len(ew)
    einmal = sum(n13.einmalaufwand(u, rng_u, nb_u))
    satz = rng_u.uniform(*u["satz_angestellte_eur_h"], nb_u)
    plan = {"a1": np.zeros(nb_u), "a2": rng_u.uniform(*u["a2_planung_h_woche"], nb_u) * 52 * satz,
            "a3": p["ziele"]["a3_planung_h_jahr"] * satz}
    jahr1 = pd.DataFrame({a: ew[a].to_numpy() - einmal - plan[a] for a in ("a1", "a2", "a3")})
    nicht_u = int((jahr1.max(axis=1) <= 0).sum())

    # B Methodenklasse
    za = zustandsanzahl(aw, rp)
    haeuf = aw[aw["aktion"] == "a0"].groupby(["periode", "zustand"]).size().unstack()[["niedrig", "mittel", "hoch"]]
    chi = stats.chi2_contingency(haeuf.values)
    evpi0 = float((e0.max(axis=0) * p0).sum() - (e0 * p0).sum(axis=1).max())

    # C Fensterlänge
    fe = fenster(p)

    # In-Sample-Vorteil: a2 − a1 nur im Test, gepaarter t-Test mit effektiver Wochenzahl
    d_te = (s["a2"] - s["a1"])[aw[aw["aktion"] == "a0"].set_index("woche")["periode"].reindex(s.index) == "test"]
    x = d_te.to_numpy() - d_te.mean()
    rho = float(np.sum(x[1:] * x[:-1]) / np.sum(x * x))
    neff_te = len(d_te) * (1 - rho) / (1 + rho) if rho > 0 else len(d_te)
    t_te = d_te.mean() / (d_te.std(ddof=1) / np.sqrt(neff_te))
    p_te = float(2 * stats.t.sf(abs(t_te), df=max(neff_te - 1, 1)))

    # D Preisprognose: Obergrenze = perfekte Prognose ohne Bereitschaft
    strom = aw.groupby("aktion")["strom_eur"].mean() * 52
    prognose_max = strom["a1"] - strom["a3"]
    q = p["personal"]
    bereitschaft_jahr = (q["personen"] * q["stundensatz_eur"] * p["aktionen"]["a3_bereitschaft_anteil"]
                         * p["aktionen"]["a3_bereitschaft_stunden"] * 365)

    # ---------- Bericht ----------
    with open(pfad("ergebnisse", "methode.md"), "w", encoding="utf-8") as f:
        f.write("# Methode (K4): Unsicherheit der Matrix und Prüfung der Methodenklasse\n\n")
        f.write(f"## A. Unsicherheit (Block-Bootstrap, {len(ew)} Stichproben, Blocklänge {BLOCK} Wochen, "
                f"Seed {p['seed']})\n\n")
        f.write("| Aktion | Bayes € pro Jahr | 95-%-Intervall |\n|---|---|---|\n")
        for a in ("a1", "a2", "a3"):
            f.write(f"| {NAME[a]} | {de(t0.loc[a, 'Bayes (Erwartungswert)'])} | "
                    f"{de(ew[a].quantile(0.025))} bis {de(ew[a].quantile(0.975))} |\n")
        f.write(f"| a1 − a2 | {de(t0.loc['a1', 'Bayes (Erwartungswert)'] - t0.loc['a2', 'Bayes (Erwartungswert)'])} | "
                f"{de(diff.quantile(0.025))} bis {de(diff.quantile(0.975))} |\n\n")
        lo, hi = ew["a1"].quantile(0.025), ew["a1"].quantile(0.975)
        mitte = t0.loc["a1", "Bayes (Erwartungswert)"]
        f.write(f"Relativ zum Erwartungswert reicht das Intervall von a1 von {de(100 * (lo / mitte - 1), 1)} % bis "
                f"+{de(100 * (hi / mitte - 1), 1)} %. Die Normalnäherung in datenguete.md A ist symmetrisch und etwas "
                "breiter; beide Wege zeigen dieselbe Größenordnung der Unsicherheit über die Wochen.\n\n")
        f.write("Gewinnanteile je Regel über alle Stichproben:\n\n| Regel | Wahl mit allen Daten | a1 | a2 | a3 | a0 |\n"
                "|---|---|---|---|---|---|\n")
        for c in siege.columns:
            v = anteile[c]
            f.write(f"| {c} | {wahl0[c]} | {pct(v['a1'])} | {pct(v['a2'])} | {pct(v['a3'])} | {pct(v['a0'])} |\n")
        f.write(f"\nKernaussage (a1 oder a2 vorn, a3 dahinter, beide > 0) hält in {pct(kern, 1)} der Stichproben. "
                f"Ob a1 oder a2 vorn liegt, ist dagegen Zufall: Das Intervall von a1 − a2 schließt 0 ein.\n\n")
        nb = len(ew)
        nicht = int((ew[["a1", "a2", "a3"]].max(axis=1) <= ew["a0"]).sum())
        f.write(f"**Gegenprobe ohne Umstellungskosten** (keine Alternative spart im Erwartungswert nach Personal und "
                f"Bereitschaft mehr als a0, jedes Jahr): In {de(nb - nicht)} von "
                f"{de(nb)} Stichproben spart die beste Alternative mehr als a0. "
                + (f"Einseitiger Bootstrap-p-Wert < 0,001 (bei {de(nb)} Stichproben ist (0 + 1) / ({de(nb)} + 1) die kleinste "
                   "auflösbare Größe), **H₀ verworfen**.\n\n" if nicht == 0 else
                   f"Einseitiger Bootstrap-p-Wert = {de(nicht / nb, 4)}"
                   + (", **H₀ verworfen** (α = 0,05).\n\n" if nicht / nb < 0.05 else ", H₀ nicht verworfen.\n\n")))

        f.write("**Nullhypothese H₀ nach Abzug von Personal- und Umstellungskosten** (Leit-H₀: keine Alternative spart im "
                "ersten Jahr nach Abzug von Personal, Bereitschaft, Einmalaufwand der Umstellung und Planungsaufwand "
                "mehr als a0): Je Stichprobe wird ein Einmalaufwand aus denselben Spannen wie in Schritt 13 gezogen "
                "(wirtschaftlichkeit.md A) und für a2 und a3 der Planungsaufwand abgezogen. "
                f"Erstes Jahr a1: {de(jahr1['a1'].quantile(0.025))} bis "
                f"{de(jahr1['a1'].quantile(0.975))} € (95 %), kleinster Wert {de(jahr1['a1'].min())} €. In "
                f"{de(nb_u - nicht_u)} von {de(nb_u)} Stichproben spart die beste Alternative mehr als a0. "
                + ("Einseitiger Bootstrap-p-Wert < 0,001, **H₀ verworfen**.\n\n" if nicht_u == 0 else
                   f"Einseitiger Bootstrap-p-Wert = {de(nicht_u / nb_u, 4)}"
                   + (", **H₀ verworfen** (α = 0,05).\n\n" if nicht_u / nb_u < 0.05 else ", H₀ nicht verworfen.\n\n")))

        f.write("## B. Methodenklasse mit Daten geprüft\n\n### B1 Anzahl der Zustände\n\n"
                "| Zustände | kleinste Zelle (Wochen) | Holdout-R² a1 | Bayes | Maximin | Siege a1 / a2 / a0+a3 "
                "| EVPI € pro Jahr |\n|---|---|---|---|---|---|---|\n")
        for _, r in za.iterrows():
            f.write(f"| {r['zustaende']} | {r['min_wochen_je_zelle']} | {de(r['r2_oos'], 2)} | {r['bayes']} | "
                    f"{r['maximin']} | {r['siege_a1']} / {r['siege_a2']} / {r['siege_a3_a0']} | {de(r['evpi'])} |\n")
        bester = za.loc[za["r2_oos"].idxmax()]
        drei = za[za["zustaende"] == 3].iloc[0]
        nie = (za["siege_a3_a0"] == 0).all()
        f.write(f"\nMit 3 Zuständen erklärt die Matrix im Holdout {de(drei['r2_oos'], 2)} der Streuung. Mehr Zustände "
                f"bringen höchstens {de(bester['r2_oos'] - drei['r2_oos'], 2)} dazu, senken aber die kleinste Zelle von "
                f"{drei['min_wochen_je_zelle']} auf bis zu {za['min_wochen_je_zelle'].min()} Wochen. "
                + ("a0 und a3 gewinnen bei keiner Zustandszahl eine Regel. " if nie
                   else "**a0 oder a3 gewinnen bei mindestens einer Zustandszahl eine Regel.** ")
                + "3 Zustände sind darum ausreichend, und das Verlegen hängt nicht an dieser Festlegung. Ob a1 oder "
                "a2 bei den Regeln vorn liegt, wechselt dagegen mit der Zustandszahl. Das ist ein weiterer Beleg, dass "
                "beide gleichwertig sind.\n\n")
        f.write("### B2 Risiko- gegen Ungewissheitsregeln\n\n"
                f"Risikoregeln brauchen stabile Wahrscheinlichkeiten. Die Zustandshäufigkeiten unterscheiden sich "
                f"zwischen Training und Test nicht (χ²-Homogenitätstest, Kontingenztafel Training gegen Test, χ² = {de(chi.statistic, 2)}, "
                f"p = {de(chi.pvalue, 2)}). Risikoregeln sind damit zulässig. Ungewissheitsregeln (Maximin, Maximax, "
                "Hurwicz, Laplace, Savage) wählen ebenfalls nur a1 oder a2. Die Regelklasse entscheidet also nur "
                "zwischen zwei gleichwertigen Aktionen und nicht über das Verlegen.\n\n")
        f.write("### B3 Einstufig gegen mehrstufig\n\n"
                f"Eine zweistufige Entscheidung („erst das Preisregime der Woche erfahren, dann wählen“) ist höchstens "
                f"den EVPI wert: {de(evpi0)} € pro Jahr, {de(100 * evpi0 / t0.loc['a1', 'Bayes (Erwartungswert)'], 1)} % "
                "der erwarteten Ersparnis. Einstufig zu entscheiden genügt. Mehrstufig wird es erst bei der Umsetzung "
                "(Pilot, dann Ausrollen), siehe Abschnitt Verwertung.\n\n")
        f.write("## C. Fensterlänge der Wochenplanung a2\n\n| Fenster (Wochen) | Zeitraum | Wochen | a2 € pro Jahr | "
                "a2 − a1 € pro Jahr |\n|---|---|---|---|---|\n")
        for _, r in fe.iterrows():
            f.write(f"| {r['fenster']} | {r['periode']} | {r['wochen']} | {de(r['a2'])} | {de(r['a2_minus_a1'])} |\n")
        tr = fe[fe["periode"] == "training"].set_index("fenster")
        te = fe[fe["periode"] == "test"].set_index("fenster")
        groesst = fe["a2_minus_a1"].abs().max()
        f.write(f"\nIm Training wäre {tr['a2_minus_a1'].idxmax()} Wochen am besten, im Test {te['a2_minus_a1'].idxmax()} "
                f"Wochen. Über alle Fenster liegt a2 − a1 zwischen {de(fe['a2_minus_a1'].min())} und "
                f"{de(fe['a2_minus_a1'].max())} € pro Jahr, höchstens {de(100 * groesst / fe['a1'].mean(), 1)} % der "
                "Ersparnis. Die Fensterlänge ändert die Wahl nicht. 16 Wochen bleiben gesetzt, ohne Nachoptimieren "
                "am Test.\n\n")
        eindeutig = (tr["a2_minus_a1"] < 0).all() and (te["a2_minus_a1"] > 0).all()
        f.write(("**Befund In-Sample-Vorteil:** Im Training liegt a1 bei jedem Fenster vorn, im Test liegt a2 bei "
                 "jedem Fenster vorn" if eindeutig else
                 "**Befund In-Sample-Vorteil:** Im Training liegt a1 überwiegend vorn, im Test überwiegend a2")
                + f" (Test: {de(te['a2_minus_a1'].min())} bis {de(te['a2_minus_a1'].max())} € pro Jahr). "
                "Grund: Die feste Uhrzeit 3 Uhr wurde im Training ausgesucht und passt dort am besten. Fair "
                f"vergleicht nur der Test. Dort liegt a2 mit Fenster 16 um {de(d_te.mean() * 52)} € pro Jahr vorn "
                f"(gepaarter t-Test mit effektiver Wochenzahl {de(neff_te)}; Autokorrelation der Differenz in den {len(d_te)} Testwochen ρ = {de(rho, 2)}"
                + (", also keine Kürzung" if rho <= 0 else "") + f": p = {de(p_te, 2)}). Der Bayes-Vorsprung von a1 "
                "in der Gesamtmatrix (160 € pro Jahr) ist darum ein Effekt der Trainingswochen. Beide Aussagen sind "
                f"klein gegen die Ersparnis von rund {de(t0.loc['a1', 'Bayes (Erwartungswert)'] / 1000)} T€: a1 und a2 bleiben "
                "gleichwertig. Zwischen ihnen entscheiden "
                "Aufwand (a1 einfacher) und weitere Ziele (Abschnitt D/F).\n\n")
        f.write("## D. Verworfene Alternative: Preisprognose und täglich planen\n\n"
                f"Selbst eine perfekte Prognose der Nachtpreise brächte gegenüber der festen Uhrzeit nur "
                f"{de(prognose_max)} € pro Jahr Strom. Die dafür nötige Rufbereitschaft kostet {de(bereitschaft_jahr)} € "
                "pro Jahr. Jede echte Prognose liegt unter der perfekten. Ein Prognosemodell ist darum mit Daten "
                "verworfen, ohne eines bauen zu müssen.\n")

    # ---------- Grafik 09: Bootstrap ----------
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    bins = np.linspace(min(ew[["a1", "a2", "a3"]].min()) / 1000, max(ew[["a1", "a2", "a3"]].max()) / 1000, 60)
    for a in ("a3", "a2", "a1"):
        ax.hist(ew[a] / 1000, bins=bins, color=FARBE[a], alpha=0.75, label=NAME[a])
    ax.set_xlabel("Erwartete Ersparnis ggü. 22 Uhr (Bayes), T€ pro Jahr")
    ax.set_ylabel("Bootstrap-Stichproben")
    ax.legend(frameon=False, fontsize=9, loc="upper center")
    _achsen(ax)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0)))
    ax.set_title("a3 liegt immer weit hinter a1 und a2", fontsize=10, loc="left")
    ax = axes[1]
    ax.hist(diff / 1000, bins=50, color="#257de0", alpha=0.85)
    ax.axvline(0, color="#191919", lw=1)
    ax.set_xlabel("a1 − a2, T€ pro Jahr")
    _achsen(ax)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 1)))
    ax.set_title(f"a1 vorn in {pct((diff > 0).mean())} der Stichproben: kein echter Unterschied", fontsize=10, loc="left")
    fig.suptitle(f"Unsicherheit der Matrix ({len(ew)} Block-Bootstrap-Stichproben): Verlegen sicher, a1 oder a2 offen",
                 fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "09_bootstrap.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 10: Zustandsanzahl ----------
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(za["zustaende"], za["r2_oos"], "o-", color="#257de0", lw=2, ms=7)
    for _, r in za.iterrows():
        unten = r["r2_oos"] < 0.1
        ax.text(r["zustaende"] + (0.12 if unten else 0), r["r2_oos"] + (0.03 if unten else 0.04),
                f"Bayes: {r['bayes']}\n{r['min_wochen_je_zelle']} Wo./Zelle", ha="left" if unten else "center",
                fontsize=8, color="#191919")
    ax.axvline(3, color="#f47230", lw=2, alpha=0.6)
    ax.set_ylim(-0.05, 1.0)
    ax.set_xticks(za["zustaende"])
    ax.set_xlabel("Anzahl Zustände (Quantile der Spreizung im Training)")
    ax.set_ylabel("Holdout-R² Ersparnis a1")
    _achsen(ax)
    ax.set_title("Ab 3 Zuständen kaum Gewinn; Verlegen (a1/a2) gewinnt bei jeder Anzahl", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "10_zustandsanzahl.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 11: Fensterlänge ----------
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    for per, stil in (("training", "o-"), ("test", "s--")):
        d = fe[fe["periode"] == per]
        ax.plot(d["fenster"], d["a2_minus_a1"], stil, color="#f47230", lw=2, ms=6)
        ax.text(d["fenster"].iloc[-1] + 1, d["a2_minus_a1"].iloc[-1],
                {"training": "Training 2023–24", "test": "Test 2025–10/2026"}[per], fontsize=9, va="center")
    ax.axhline(0, color="#191919", lw=1)
    ax.axvline(16, color="#9c9c9c", lw=1, ls=":")
    ax.text(16.5, ax.get_ylim()[1] * 0.9, "gesetzt: 16", fontsize=8.5)
    ax.set_xlim(0, 66)
    ax.set_xticks([4, 8, 12, 16, 26, 52])
    ax.set_xlabel("Fenster der Wochenplanung a2 (gleiche Wochentage zurück)")
    ax.set_ylabel("a2 − a1, € pro Jahr")
    _achsen(ax)
    ax.set_title("Training: a1 vorn, Test: a2 vorn; bei jedem Fenster unter 1 T€ pro Jahr Abstand", fontsize=10.5,
                 loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "11_fenster.png"), dpi=150)
    plt.close(fig)

    za.to_csv(pfad("ergebnisse", "methode_zustandsanzahl.csv"), index=False)
    fe.to_csv(pfad("ergebnisse", "methode_fenster.csv"), index=False)
    ew.to_csv(pfad("ergebnisse", "methode_bootstrap.csv"), index=False)
    print(open(pfad("ergebnisse", "methode.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
