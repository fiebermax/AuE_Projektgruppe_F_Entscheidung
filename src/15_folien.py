"""Schritt 15: Grafiken und Kennzahlen, die nur für die Kernfolien gebraucht werden.

Paketverantwortung (Prüfung und Entscheidung): je Folie die vortragende Person: R1 Chiara Schamper (Folien 1–4, 14), R2 Max Fieber (5, 6, 13), R3 Susan Jaturat (7–9), R4 Carolin Krema (10–12). Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Jede Folienzahl, die nicht schon in einem anderen Ergebnis steht, wird hier aus den Daten berechnet und in
ergebnisse/folien.md geschrieben (Kennzahlenregister der Folien). Folie für Folie ergänzt.

Folie 2: Preisprofil der Nacht. Mittlerer Preis des 2-h-Blocks je Startstunde 22–4 Uhr, Training und Test
(2023–10/2026, ohne Krisenjahr 2022), mit Quartilsband; Abstand a1 zu a2 beim Erwartungswert.
Folie 5: Störszenarien aus Schritt 7 (Auswahl von 9 der 13, große Schrift für die Folie; alle 13 im Anhang der Präsentation und in Grafik 04).
Folie 6: Wochenspreizung 2023–10/2026 nach Regime (Grenzen aus dem Training) und 2022 als Krise, große Schrift.
Folie 7: Ergebnismatrix (Schritt 5) mit Erwartungswert je Aktion; H₀-Prüfung aus dem Bootstrap (Schritt 9).
Folie 8: Wahl der 8 Regeln (regeln.csv) und ihre Gewinnanteile a1/a2 im Bootstrap (Tabelle aus methode.md).
Folie 9: Wert der Information (EVPI des Preisregimes, perfekte Nachtpreis-Prognose) gegen die Kosten der Rufbereitschaft,
gleiche Rechnung wie Schritt 6 und 9.
Folie 10: AHP-Nutzwert je zulässiger Aktion, gestapelt nach Kriterium (ziele_beitraege.csv aus Schritt 14).
Folie 11: Kippgewicht der Ersparnis (3 Uhr gegen 22 Uhr), gleiche Rechnung wie Schritt 14; Gegenbelege aus Schritt 10.
Folie 12: Pilot gegen direkte Einführung (pilot.csv aus Schritt 13), Erwartungswert und schlechtester Fall.
Folie 13: Kennzahl (gleitendes 8-Wochen-Mittel) 2023–10/2026 mit Warn- und Rücknahmeschwelle und dem Szenario
„Tal kehrt sich um“ ab 2025, mit denselben Funktionen wie Schritt 11.
Folie 14: Erwartungswert je Aktion (regeln.csv) mit dem Grund, warum sie ausscheidet oder gewählt wird.
Ausgabe: ergebnisse/folien.md, grafiken/24_preisprofil_nacht.png, grafiken/25_stoerszenarien_folie.png,
grafiken/26_regime_folie.png, grafiken/27_matrix_folie.png,
grafiken/28_regeln_folie.png, grafiken/29_information_folie.png,
grafiken/30_ziele_folie.png, grafiken/31_kipp_folie.png,
grafiken/32_pilot_folie.png, grafiken/33_steuerung_folie.png,
grafiken/34_schluss_folie.png
"""
import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from gemeinsam import de, params, pct, pfad  # noqa: E402

REIHE = [22, 23, 0, 1, 2, 3, 4]
FARBE = {"ew_a1": "#257de0", "ew_a2": "#f47230", "ew_a3": "#00b894"}
NAME = {"ew_a1": "a1 fest 3 Uhr", "ew_a2": "a2 wöchentlich", "ew_a3": "a3 täglich"}
AUSWAHL = ["Basis (Daten wie geliefert)", "σ = 5 €/MWh", "σ = 15 €/MWh", "σ = 20 €/MWh", "Strommenge × 0,50",
           "Strommenge × 1,25", "Dauer 1 h statt 2 h", "Dauer 3 h statt 2 h", "25 % der Nächte fehlen"]
KURZ = {"Basis (Daten wie geliefert)": "Daten wie geliefert", "σ = 5 €/MWh": "Preisfehler σ 5 €",
        "σ = 15 €/MWh": "Preisfehler σ 15 €", "σ = 20 €/MWh": "Preisfehler σ 20 €",
        "Strommenge × 0,50": "Strom 2 MW (× 0,5)", "Strommenge × 1,25": "Strom 5 MW (× 1,25)",
        "Dauer 1 h statt 2 h": "Dauer 1 h", "Dauer 3 h statt 2 h": "Dauer 3 h", "25 % der Nächte fehlen": "25 % Nächte fehlen"}


def grafik_stoerung():
    d = pd.read_csv(pfad("ergebnisse", "datenguete_szenarien.csv"))
    fig, ax = plt.subplots(figsize=(9, 6))
    for i, sz in enumerate(AUSWAHL):
        g = d[d["szenario"] == sz]
        for k, (sp, dy) in enumerate((("ew_a1", -0.18), ("ew_a2", 0.0), ("ew_a3", 0.18))):
            v = g[sp] / 1000
            if len(v) > 1:
                ax.plot([v.quantile(0.025), v.quantile(0.975)], [i + dy] * 2, color=FARBE[sp], lw=2.5)
            ax.scatter(v.mean(), i + dy, color=FARBE[sp], s=70, zorder=3, edgecolor="white",
                       label=NAME[sp] if i == 0 else None)
    ax.axvspan(-12, 0, color="#fde8e8", zorder=0)
    ax.text(-6, len(AUSWAHL) - 0.55, "Verlust", ha="center", va="bottom", fontsize=13, color="#a33")
    ax.text(84, len(AUSWAHL) - 0.55, "Ersparnis →", ha="right", va="bottom", fontsize=13, color="#0c2435")
    ax.set_xlim(-12, 85)
    ax.axvline(0, color="#0c2435", lw=1.2)
    ax.set_yticks(range(len(AUSWAHL)), [KURZ[a] for a in AUSWAHL], fontsize=19)
    ax.invert_yaxis()
    ax.set_xlabel("Erwartete Ersparnis ggü. 22 Uhr, T€ pro Jahr", fontsize=19)
    ax.tick_params(axis="x", labelsize=19)
    ax.grid(axis="x", color="#e6e6e6", lw=0.8)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False, fontsize=17,
              handletextpad=0.2, columnspacing=1.0)
    fig.text(0.01, 0.01, "Links von 0 = Verlust ggü. 22 Uhr: nur a3 bei halbem Strom, die Rufbereitschaft frisst die Ersparnis auf\n"
             "Punkt = Mittel, Strich = mittlere 95 % von 40 Läufen · σ = künstlicher Preisfehler je Stunde",
             fontsize=13, color="#627384")
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "25_stoerszenarien_folie.png"), dpi=200)
    plt.close(fig)


def preisprofil(n, ab):
    m = n[n["nacht"] >= ab]
    g = m.groupby("start_h")["preis_mittel"]
    return pd.DataFrame({"mittel": g.mean(), "q25": g.quantile(0.25), "q75": g.quantile(0.75),
                         "naechte": g.count()}).loc[REIHE]


def grafik_regime():
    import numpy as np
    w = pd.read_csv(pfad("data", "processed", "wochen.csv"))
    wk = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)
    pz = wk["p"]
    normal = w[w["periode"].isin(["training", "test"])]
    krise = w[w["periode"] == "stresstest"]
    farbe = {"niedrig": "#c9d6ff", "mittel": "#7f9cff", "hoch": "#2251ff"}
    bins = np.arange(0, 135, 5)
    fig, (o, u) = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True, height_ratios=[2.2, 1])
    zs = ("niedrig", "mittel", "hoch")
    g1, g2 = np.quantile(w.loc[w["periode"] == "training", "spreizung_eur_mwh"], [1 / 3, 2 / 3])
    text = {"niedrig": f"niedrig: unter {de(g1, 2)} €  →  {pct(pz['niedrig'], 0)}",
            "mittel": f"mittel: {de(g1, 2)} bis {de(g2, 2)} €  →  {pct(pz['mittel'], 0)}",
            "hoch": f"hoch: über {de(g2, 2)} €  →  {pct(pz['hoch'], 0)}"}
    o.hist([normal.loc[normal["zustand"] == z, "spreizung_eur_mwh"] for z in zs], bins=bins, stacked=True,
           color=[farbe[z] for z in zs], edgecolor="white", label=[text[z] for z in zs])
    u.hist(krise["spreizung_eur_mwh"], bins=bins, color="#9c9c9c", edgecolor="white")
    hoch22 = (krise["zustand"] == "hoch").mean()
    o.set_title(f"Wie viel teurer ist 22 Uhr als die billigsten 2 Stunden der Nacht? {len(normal)} Wochen 2023–10/2026",
                fontsize=14.5, loc="left")
    u.set_title(f"2022 (Energiekrise): {pct(hoch22, 0)} der Wochen „hoch“ → eigenes Krisenszenario",
                fontsize=17, loc="left")
    u.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True, nbins=3))
    for ax in (o, u):
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.tick_params(labelsize=16)
    o.legend(loc="center right", fontsize=15, frameon=False, title="Lage: Preisunterschied  →  Anteil der Wochen",
             title_fontsize=14, alignment="left")
    o.tick_params(labelbottom=True)
    o.set_ylabel("Anzahl Wochen", fontsize=16)
    u.set_ylabel("Anzahl Wochen", fontsize=16)
    o.set_xlabel("Preis 22–24 Uhr minus billigste 2 Stunden der Nacht (meist Start 2–4 Uhr), €/MWh", fontsize=15)
    u.set_xlabel("Preis 22–24 Uhr minus billigste 2 Stunden der Nacht (meist Start 2–4 Uhr), €/MWh", fontsize=15)
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "26_regime_folie.png"), dpi=200)
    plt.close(fig)


def grafik_matrix(reg):
    """Ergebnismatrix in T€ mit Erwartungswert-Spalte; Erwartungswert muss zu regeln.csv passen."""
    import matplotlib.colors as mc
    m = pd.read_csv(pfad("ergebnisse", "matrix.csv"), index_col=0)
    wk = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)
    pz = wk["p"]
    zs = list(pz.index)
    ew = (m[zs] * pz[zs]).sum(axis=1)
    for a in ("a1", "a2", "a3"):
        assert abs(ew[a] - reg[a]) < 10, "Folie 7: Erwartungswert passt nicht zu regeln.csv"
    ew = reg.reindex(m.index)          # angezeigt wird der Wert aus regeln.csv (dieselbe Zahl wie auf Folie 1)
    reihen = ["a1", "a2", "a3", "a0"]
    name = {"a1": "a1 fest 3 Uhr", "a2": "a2 wöchentlich", "a3": "a3 täglich", "a0": "a0 heute 22 Uhr"}
    cmap = mc.LinearSegmentedColormap.from_list("blau", ["#f3f6f9", "#7f9cff", "#2251ff", "#051c2c"])
    hoechst = m[zs].to_numpy().max()
    fig, ax = plt.subplots(figsize=(10, 5.2))
    spalten = [(i, z, m[z]) for i, z in enumerate(zs)] + [(len(zs) + 0.25, "ew", ew)]
    for j, a in enumerate(reihen):
        y = len(reihen) - 1 - j
        for x, z, werte in spalten:
            v = werte[a]
            ant = max(v, 0) / hoechst
            ax.add_patch(plt.Rectangle((x + 0.02, y + 0.03), 0.96, 0.94, color=cmap(ant), lw=0))
            ax.text(x + 0.5, y + 0.5, de(v / 1000 + 0.0, 1), ha="center", va="center", fontsize=21,
                    color="white" if ant > 0.45 else "#0c2435", fontweight="bold" if z == "ew" else "normal")
        ax.text(-0.08, y + 0.5, name[a], ha="right", va="center", fontsize=18, color="#0c2435")
    for x, z, _ in spalten:
        kopf = ("Erwartungs-\nwert" if z == "ew"
                else f"{z}\np = {de(pz[z], 3)}\n{int(wk.loc[z, 'wochen'])} Wochen")
        ax.text(x + 0.5, len(reihen) + 0.12, kopf, ha="center", va="bottom", fontsize=15.5, color="#0c2435",
                fontweight="bold" if z == "ew" else "normal")
    ax.set_xlim(-2.2, len(zs) + 1.3)
    ax.set_ylim(0, len(reihen) + 0.9)
    ax.axis("off")
    fig.text(0.01, 0.01, f"Nettoersparnis ggü. 22 Uhr in T€ pro Jahr · Erwartungswert = Σ p × Zelle · {int(wk['wochen'].sum())} Wochen 2023–10/2026",
             fontsize=13, color="#627384")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "27_matrix_folie.png"), dpi=200)
    plt.close(fig)
    return ew


def regel_anteile():
    """Gewinnanteile je Regel im Bootstrap, gelesen aus der Tabelle in methode.md (Schritt 9)."""
    zeilen = open(pfad("ergebnisse", "methode.md"), encoding="utf-8").read().split("Gewinnanteile")[1].splitlines()
    t = {}
    for z in zeilen:
        teile = [x.strip() for x in z.strip().strip("|").split("|")]
        if len(teile) == 6 and teile[2].endswith("%"):
            t[teile[0]] = {"wahl": teile[1], **{a: int(teile[i].rstrip(" %")) / 100
                                                  for i, a in enumerate(["a1", "a2", "a3", "a0"], 2)}}
        elif t and not z.strip():
            break
    return pd.DataFrame(t).T


def grafik_regeln():
    reg = pd.read_csv(pfad("ergebnisse", "regeln.csv"), index_col=0).drop(columns="σ")
    wahl = reg.idxmax()
    wahl["Savage-Niehans (max. Bedauern)"] = reg["Savage-Niehans (max. Bedauern)"].idxmin()
    ant = regel_anteile().loc[reg.columns]
    assert (ant["wahl"] == wahl).all(), "Folie 8: Wahl in methode.md passt nicht zu regeln.csv"
    kurz = {"Savage-Niehans (max. Bedauern)": "Savage-Niehans", "Bayes (Erwartungswert)": "Bayes",
            "Hurwicz λ=0.5": "Hurwicz λ = 0,5", "Hodges-Lehmann β=0.5": "Hodges-Lehmann", "μ − 0.5·σ": "μ − 0,5·σ"}
    ant = ant.sort_values("a1")
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for i, (r, z) in enumerate(ant.iterrows()):
        ax.barh(i, z["a1"], color="#257de0", height=0.7)
        ax.barh(i, z["a2"], left=z["a1"] + 0.004, color="#f47230", height=0.7)
        for anteil, x0, a in ((z["a1"], 0, "a1"), (z["a2"], z["a1"], "a2")):
            if anteil >= 0.1:
                ax.text(x0 + anteil / 2, i, pct(anteil, 0), ha="center", va="center", fontsize=16, color="white",
                        fontweight="bold" if wahl[r] == a else "normal")
        ax.text(1.03, i, "fest" if wahl[r] == "a1" else "wöchentl.", va="center", fontsize=16,
                color="#0c2435", fontweight="bold")
    ax.set_yticks(range(len(ant)), [kurz.get(r, r) for r in ant.index], fontsize=17)
    ax.set_xlim(0, 1)
    ax.set_xticks([])
    ax.text(1.03, len(ant) - 0.35, "Wahl", fontsize=15, color="#627384")
    for s_ in ("top", "right", "bottom", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(left=False)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color="#257de0"), plt.Rectangle((0, 0), 1, 1, color="#f47230")],
              labels=["a1 fest 3 Uhr", "a2 wöchentlich"], ncol=2, loc="lower left", bbox_to_anchor=(0, 1.0),
              fontsize=16, frameon=False)
    n_bs = len(pd.read_csv(pfad("ergebnisse", "methode_bootstrap.csv")))
    fig.text(0.01, 0.01, f"Anteil der {de(n_bs)} Bootstrap-Stichproben, in denen die Regel diese Aktion wählt · "
             "a0 und a3: 0 %", fontsize=14, color="#627384")
    fig.tight_layout(rect=(0, 0.05, 0.93, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "28_regeln_folie.png"), dpi=200)
    plt.close(fig)
    return wahl, ant


def grafik_information(p, reg):
    m = pd.read_csv(pfad("ergebnisse", "matrix.csv"), index_col=0)
    wk = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)
    pz = wk["p"]
    evpi = float((m[pz.index].max(axis=0) * pz).sum() - reg.max())
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"))
    aw = aw[aw["periode"].isin(["training", "test"])]
    strom = aw.groupby("aktion")["strom_eur"].mean() * 52
    prognose = float(strom["a1"] - strom["a3"])
    q = p["personal"]
    je_anteil = q["personen"] * q["stundensatz_eur"] * p["aktionen"]["a3_bereitschaft_stunden"] * 365
    bereitschaft = je_anteil * p["aktionen"]["a3_bereitschaft_anteil"]
    werte = [("Preisregime der Woche\nvorher kennen (EVPI)", evpi, "#2251ff"),
             ("Nachtpreise exakt kennen\n(perfekte Prognose)", prognose, "#2251ff"),
             ("Kosten der Rufbereitschaft\nfür tägliche Planung", bereitschaft, "#9c9c9c")]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for i, (txt, v, c) in enumerate(werte[::-1]):
        ax.barh(i, v / 1000, color=c, height=0.6)
        ax.text(v / 1000 + 0.6, i, f"{de(v)} €", va="center", fontsize=19, color="#0c2435", fontweight="bold")
    ax.set_yticks(range(len(werte)), [w[0] for w in werte[::-1]], fontsize=17)
    ax.set_xlim(0, bereitschaft / 1000 * 1.25)
    ax.set_xlabel("€ pro Jahr, in Tausend", fontsize=16)
    ax.tick_params(axis="x", labelsize=15)
    ax.tick_params(axis="y", left=False)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis="x", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    fig.text(0.01, 0.01, f"Blau = Wert der Information gegenüber fest 3 Uhr · Grau = Kosten "
             f"({de(p['aktionen']['a3_bereitschaft_anteil'] * 100, 1)} % des Stundensatzes, "
             f"{p['aktionen']['a3_bereitschaft_stunden']} h je Nacht)", fontsize=13, color="#627384")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "29_information_folie.png"), dpi=200)
    plt.close(fig)
    return evpi, prognose, bereitschaft, prognose / je_anteil


def grafik_ziele():
    b = pd.read_csv(pfad("ergebnisse", "ziele_beitraege.csv"), index_col=0)
    w = pd.read_csv(pfad("ergebnisse", "ziele_gewichte.csv"), index_col=0)["ahp"]
    name = {"a1": "a1 fest 3 Uhr", "a0": "a0 heute 22 Uhr", "a2'": "a2' wöchentlich", "a3'": "a3' täglich"}
    farbe = {"Ersparnis": "#2251ff", "Hygiene-Puffer": "#051c2c", "Nachtbelastung": "#7f9cff",
             "Planbarkeit": "#b8c6f5", "Planungsaufwand": "#9c9c9c"}
    summe = b.sum(axis=1).sort_values()
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for i, a in enumerate(summe.index):
        links = 0.0
        for c in b.columns:
            v = b.loc[a, c]
            if v > 0:
                ax.barh(i, v - 0.003, left=links, color=farbe[c], height=0.62)
            links += v
        ax.text(links + 0.012, i, de(links, 3), va="center", fontsize=19, color="#0c2435", fontweight="bold")
    ax.set_yticks(range(len(summe)), [name[a] for a in summe.index], fontsize=18)
    ax.set_xlim(0, max(0.75, summe.max() + 0.12))
    ax.set_xlabel("AHP-Nutzwert (0 = in jedem Kriterium die schlechteste, 1 = die beste Aktion)", fontsize=15)
    ax.tick_params(axis="x", labelsize=14)
    ax.tick_params(axis="y", left=False)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 1)))
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=farbe[c]) for c in b.columns],
               labels=[f"{c} {pct(w[c], 1)}" for c in b.columns], ncol=2, loc="upper left",
               bbox_to_anchor=(0.01, 0.99), fontsize=15, frameon=False, title="Kriterium und AHP-Gewicht",
               title_fontsize=14, alignment="left")
    fig.tight_layout(rect=(0, 0, 1, 0.80))
    fig.savefig(pfad("ergebnisse", "grafiken", "30_ziele_folie.png"), dpi=200)
    plt.close(fig)
    return summe


def grafik_kipp():
    import numpy as np
    b = pd.read_csv(pfad("ergebnisse", "ziele_beitraege.csv"), index_col=0)
    w = pd.read_csv(pfad("ergebnisse", "ziele_gewichte.csv"), index_col=0)
    norm = b / w["ahp"]
    rest = w["ahp"].iloc[1:] / w["ahp"].iloc[1:].sum()
    g = np.linspace(0, 1, 1001)
    kurve = {a: g * norm.loc[a].iloc[0] + (1 - g) * (norm.loc[a].iloc[1:] * rest).sum() for a in ("a1", "a0")}
    diff = kurve["a1"] - kurve["a0"]
    w_stern = float(g[np.argmax(diff > 0)])
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.axvspan(0, w_stern * 100, color="#f3f6f9", zorder=0)
    ax.plot(g * 100, kurve["a0"], color="#9c9c9c", lw=3.5)
    ax.plot(g * 100, kurve["a1"], color="#257de0", lw=3.5)
    ax.text(101, kurve["a1"][-1], "a1 fest 3 Uhr", va="center", fontsize=17, color="#0c2435")
    ax.text(101, kurve["a0"][-1], "a0 heute 22 Uhr", va="center", fontsize=17, color="#0c2435")
    ax.text(w_stern * 50, 0.04, "22 Uhr vorn", ha="center", fontsize=18, color="#627384")
    ax.text(w_stern * 100 + (100 - w_stern * 100) / 2, 0.04, "3 Uhr vorn", ha="center", fontsize=18, color="#2251ff")
    ax.axvline(w_stern * 100, color="#0c2435", lw=1.5)
    ax.text(w_stern * 100 + 1.2, 0.13, f"Kipppunkt\n{pct(w_stern, 1)}", ha="left", fontsize=15, color="#0c2435",
            fontweight="bold")
    ax.axvline(w["ahp"].iloc[0] * 100, color="#2251ff", lw=1.5, ls=":")
    ax.text(w["ahp"].iloc[0] * 100 + 1.5, 0.22, f"unser AHP-Gewicht {pct(w['ahp'].iloc[0], 1)}", fontsize=17,
            color="#2251ff", zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=3))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("Gewicht der Ersparnis in %, übrige Ziele im AHP-Verhältnis", fontsize=16)
    ax.set_ylabel("AHP-Nutzwert", fontsize=16)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 1)))
    ax.tick_params(labelsize=15)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    fig.tight_layout(rect=(0, 0, 0.84, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "31_kipp_folie.png"), dpi=200)
    plt.close(fig)
    return w_stern, float(w["ahp"].iloc[0])


def grafik_pilot():
    t = pd.read_csv(pfad("ergebnisse", "pilot.csv"), index_col=0)
    name = {"A direkt": "direkt\neinführen", "B Pilot": "8 Wochen\nPilot", "C nicht": "nicht\neinführen"}
    farbe = {"A direkt": "#9c9c9c", "B Pilot": "#2251ff", "C nicht": "#d5dee7"}
    fig, (l, r) = plt.subplots(1, 2, figsize=(10, 5.0), gridspec_kw={"width_ratios": [3, 2]})
    for ax, spalte, titel, zeilen in ((l, "erwartungswert_eur", f"Erwartungswert 3 Jahre ({pct(params()['pilot']['p_problem'], 0)} Risiko)", list(t.index)),
                                      (r, "schlechtester_fall_eur", "Wenn 3 Uhr nicht trägt",
                                       ["A direkt", "B Pilot"])):
        werte = t.loc[zeilen, spalte] / 1000
        ax.bar(range(len(zeilen)), werte, color=[farbe[z] for z in zeilen], width=0.6)
        spanne = werte.max() - min(werte.min(), 0)
        for i, v in enumerate(werte):
            ax.text(i, v + (0.03 * spanne if v >= 0 else -0.03 * spanne), f"{de(v, 1)} T€".replace("-", "−"), ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=17, fontweight="bold", color="#0c2435")
        ax.axhline(0, color="#0c2435", lw=1)
        ax.set_xticks(range(len(zeilen)), [name[z] for z in zeilen], fontsize=16)
        ax.set_title(titel, fontsize=17, loc="left", color="#0c2435")
        ax.set_ylim(min(werte.min(), 0) - 0.18 * spanne, werte.max() + 0.18 * spanne)
        ax.set_ylabel("T€ gegenüber 22 Uhr", fontsize=14, color="#627384")
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5, steps=[1, 2, 5, 10]))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0).replace("-", "−")))
        ax.tick_params(axis="y", labelsize=13, colors="#627384", length=0)
        ax.grid(axis="y", color="#e6e6e6", lw=0.8, zorder=0)
        ax.set_axisbelow(True)
        for s_ in ("top", "right", "left", "bottom"):
            ax.spines[s_].set_visible(False)
        ax.tick_params(axis="x", length=0)
    fig.text(0.01, 0.01, "Die beiden Teile haben verschiedene Skalen · Annahmen: params.yaml → pilot, Schritt 13",
             fontsize=13, color="#627384")
    fig.tight_layout(w_pad=3, rect=(0, 0.05, 1, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "32_pilot_folie.png"), dpi=200)
    plt.close(fig)
    return t


def grafik_steuerung(p):
    import importlib
    st11 = importlib.import_module("11_steuerung")
    st = p["steuerung"]
    d = st11.wochenkennzahl()
    d["ersparnis"] = d["strom"] + d["personal"]
    warn = st11.warnschwelle(d, st)
    gl, _, _ = st11.regeln_anwenden(d["ersparnis"], warn, st["ruecknahme_eur_woche"], st["fenster_wochen"])
    f = st11.SZENARIEN["Tal kehrt sich um"]
    e = d["strom"].where(d.index < st11.SZENARIO_START, d["strom"] * f) + d["personal"]
    gs, _, rm = st11.regeln_anwenden(e, warn, st["ruecknahme_eur_woche"], st["fenster_wochen"])
    trk = st11.erste(rm, st11.SZENARIO_START)
    ab = pd.Timestamp(p["zeitraeume"]["training"][0])
    real = d["periode"].isin(["training", "test"])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.plot(gl[real & (gl.index >= ab)], color="#2251ff", lw=3, label="echte Preise 2023–10/2026")
    sz = gs[(gs.index >= st11.SZENARIO_START - pd.Timedelta(days=7)) & (gs.index <= trk)]
    ax.plot(sz, color="#c0392b", lw=3, ls="--", label="Test: ab 2025 wäre 3 Uhr teurer als 22 Uhr")
    ax.plot([trk], [gs[trk]], marker="X", ms=16, color="#c0392b")
    ax.text(trk + pd.Timedelta(days=20), gs[trk], f"Rücknahme nach {(trk - st11.SZENARIO_START).days // 7} Wochen",
            fontsize=16, color="#c0392b", va="center")
    ax.axhline(warn, color="#f2a600", lw=2, ls="--")
    ax.axhline(st["ruecknahme_eur_woche"], color="#0c2435", lw=1.5)
    ax.text(ab + pd.Timedelta(days=5), warn + 40, f"Warnschwelle {de(warn)} €", fontsize=15, color="#0c2435")
    ax.text(ab + pd.Timedelta(days=5), st["ruecknahme_eur_woche"] + 40, "Rücknahmeschwelle 0 €", fontsize=15,
            color="#0c2435")
    ax.set_ylabel("Ersparnis je Woche, €\n(Mittel der letzten 8 Wochen)", fontsize=15)
    ax.set_title("Reinigung 3–5 Uhr statt 22–24 Uhr: Ersparnis nach Strom- und Personalkosten", fontsize=15,
                 loc="left")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0)))
    ax.tick_params(labelsize=15)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    import matplotlib.dates as mdates
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    ax.set_ylim(min(gs[trk], 0) - 350, gl[real].max() * 1.3)
    ax.legend(loc="upper center", ncol=2, fontsize=15, frameon=False)
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "33_steuerung_folie.png"), dpi=200)
    plt.close(fig)
    return warn, int((gl[real] < warn).sum()), int((gl[real] < st["ruecknahme_eur_woche"]).sum()), int(real.sum())


def grafik_schluss(reg, bericht=False):
    """Schlussgrafik; die Berichtsvariante verweist auf Abschnitte statt auf Folien."""
    reihen = ["a1", "a2", "a3", "a0"]
    name = {"a1": "a1 fest 3 Uhr", "a2": "a2 wöchentlich", "a3": "a3 täglich", "a0": "a0 heute 22 Uhr"}
    ort = ({"a2": "Abschnitt 4.4", "a3": "Abschnitte 4.1, 4.2", "a0": "Abschnitt 1.1"} if bericht else
           {"a2": "Folie 10", "a3": "Folien 7, 9", "a0": "Folie 2"})
    grund = {"a1": "Empfehlung: gleich viel Geld, einfachste Planung",
             "a2": f"gleich viel Geld, wechselnde Startzeit ({ort['a2']})",
             "a3": f"dominiert, Rufbereitschaft zu teuer ({ort['a3']})",
             "a0": f"teuerster Block der Nacht ({ort['a0']})"}
    farbe = {"a1": "#257de0", "a2": "#f47230", "a3": "#00b894", "a0": "#9c9c9c"}
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for i, a in enumerate(reversed(reihen)):
        v = reg[a] / 1000
        ax.barh(i, v, color=farbe[a], height=0.62)
        ax.text(v + 1.2, i + 0.13, f"{de(v, 1)} T€", va="center", fontsize=18, fontweight="bold", color="#0c2435")
        ax.text(v + 1.2, i - 0.2, grund[a], va="center", fontsize=14, color="#627384")
    ax.set_yticks(range(len(reihen)), [name[a] for a in reversed(reihen)], fontsize=17)
    ax.set_xlim(0, reg.max() / 1000 * 2.45)
    ax.set_xticks([])
    for s_ in ("top", "right", "bottom", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(axis="y", left=False)
    fig.text(0.01, 0.01, "Erwartete Nettoersparnis pro Jahr gegenüber 22 Uhr (Bayes, Training + Test)", fontsize=13,
             color="#627384")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "36_schluss_bericht.png" if bericht else "34_schluss_folie.png"),
                dpi=200)
    plt.close(fig)


def main():
    p = params()
    n = pd.read_csv(pfad("data", "processed", "naechte.csv"), parse_dates=["nacht"])
    ab = pd.Timestamp(p["zeitraeume"]["training"][0])
    prof = preisprofil(n, ab)
    an = pd.read_csv(pfad("data", "processed", "aktionen_naechte.csv"))
    fest = int(an.loc[an["aktion"] == "a1", "start_h"].mode()[0])          # aus dem Training bestimmt (Schritt 4)
    sq = int(p["reinigung"]["status_quo_start_h"])
    reg = pd.read_csv(pfad("ergebnisse", "regeln.csv"), index_col=0)["Bayes (Erwartungswert)"]
    heute, beste = prof.loc[sq, "mittel"], prof.loc[fest, "mittel"]
    abstand = reg["a1"] - reg["a2"]
    # Die Folienaussage „teuerster / günstigster Start“ muss aus den Daten folgen, sonst Abbruch
    assert prof["mittel"].idxmax() == sq and prof["mittel"].idxmin() == fest, "Folie 2: Aussage passt nicht mehr"

    with open(pfad("ergebnisse", "folien.md"), "w", encoding="utf-8") as f:
        f.write("# Kennzahlen der Kernfolien (nur hier berechnete Zahlen)\n\n")
        f.write(f"## Folie 2: Warum gibt es etwas zu entscheiden?\n\n"
                f"Datenbasis: {prof['naechte'].min()}–{prof['naechte'].max()} Nächte je Startstunde, "
                f"{ab:%d.%m.%Y}–{n['nacht'].max():%d.%m.%Y} (ohne Krisenjahr 2022).\n\n"
                "| Start | Ø Preis 2-h-Block €/MWh | 25 % | 75 % |\n|---|---|---|---|\n")
        for h, z in prof.iterrows():
            f.write(f"| {h} Uhr | {de(z['mittel'], 1)} | {de(z['q25'], 1)} | {de(z['q75'], 1)} |\n")
        f.write(f"\n- {sq} Uhr (heute) ist mit Ø {de(heute, 1)} €/MWh der teuerste Start der Nacht, "
                f"{fest} Uhr mit Ø {de(beste, 1)} €/MWh der günstigste ({pct(1 - beste / heute, 0)} billiger).\n"
                f"- Erwartete Ersparnis a1 fest {de(reg['a1'])} € gegen a2 wöchentlich {de(reg['a2'])} € pro Jahr: "
                f"Abstand {de(abstand)} € = {pct(abstand / reg['a1'], 1)} (Quelle: ergebnisse/regeln.csv).\n")
        # Folie 3 und 4 (Paket R1): Kosten des Wartens und Kipppunkt einer Tiefnachtzulage, aus regeln.csv
        woche = reg["a1"] / 52
        mehr = p["pilot"]["pilot_mehraufwand_eur"]
        tief_h = p["reinigung"]["dauer_h"]          # a1 liegt 3–5 Uhr vollständig im Tiefnachtfenster 0–5 Uhr
        kipp_zulage = {k: reg["a1"] / 365 / (k * tief_h) for k in (2, 3, 4)}
        assert kipp_zulage[3] > p["ziele"]["tiefnacht_zulage_eur_h"], "Folie 4: Zulagenvorschlag frisst die Ersparnis"
        f.write(f"\n## Folie 3: Was kostet Warten? (R1)\n\n"
                f"- Jede Woche, die der Beschluss später fällt, kostet im Erwartungswert {de(woche)} € "
                f"(a1 {de(reg['a1'])} € pro Jahr / 52).\n"
                f"- Der Mehraufwand des Piloten ({de(mehr)} €, params.yaml → pilot) entspricht "
                f"{de(mehr / woche, 1)} Wochen Ersparnis.\n"
                f"\n## Folie 4: Kipppunkt Tiefnachtzulage (R1)\n\n"
                f"- Eine Zulage je Person und Stunde zwischen 0 und 5 Uhr zehrt die Ersparnis von a1 vollständig auf ab "
                f"{de(kipp_zulage[3], 1)} € je Stunde ({p['personal']['personen']} Personen × {tief_h} h je Nacht); "
                f"bei 2 Personen ab {de(kipp_zulage[2], 1)} €, bei 4 Personen ab {de(kipp_zulage[4], 1)} €.\n"
                f"- Der Kipppunkt liegt beim {de(kipp_zulage[3] / p['ziele']['tiefnacht_zulage_eur_h'], 1)}-Fachen des "
                f"Diskussionsvorschlags von {de(p['ziele']['tiefnacht_zulage_eur_h'])} € je Stunde.\n")
        # Erfolgsmaß im Vergleich (R1): Rangfolge nach Strompreis je MWh gegen Nettoersparnis in €
        awm = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"))
        awm = awm[awm["periode"].isin(["training", "test"])]
        mwh = p["reinigung"]["leistung_mw"] * p["reinigung"]["dauer_h"]
        g = awm.groupby("aktion").agg(strom=("strom_eur", "sum"), naechte=("naechte", "sum"),
                                      netto=("ersparnis_eur", "mean"))
        g["eur_mwh"] = g["strom"] / (g["naechte"] * mwh)
        g["netto_jahr"] = g["netto"] * 52
        g["rang_mwh"] = g["eur_mwh"].rank(method="min").astype(int)
        g["rang_netto"] = g["netto_jahr"].rank(ascending=False, method="min").astype(int)
        best_mwh, best_netto = g["eur_mwh"].idxmin(), g["netto_jahr"].idxmax()
        assert best_mwh != best_netto, "Erfolgsmaß: Preis je MWh und Nettoersparnis wählen gleich"
        f.write("\n## Erfolgsmaß im Vergleich: Preis je MWh gegen Nettoersparnis (R1)\n\n"
                f"Training und Test ({int(awm['woche'].nunique())} Wochen), Strommenge {de(mwh)} MWh je Nacht.\n\n"
                "| Aktion | Ø Strompreis der Reinigung €/MWh | Rang nach €/MWh | Nettoersparnis € pro Jahr | "
                "Rang nach Nettoersparnis |\n|---|---|---|---|---|\n")
        for a_ in ("a0", "a1", "a2", "a3"):
            z = g.loc[a_]
            f.write(f"| {a_} | {de(z['eur_mwh'], 1)} | {int(z['rang_mwh'])} | {de(z['netto_jahr'])} | "
                    f"{int(z['rang_netto'])} |\n")
        f.write(f"\nNach dem Preis je MWh läge {best_mwh} vorn, nach der Nettoersparnis {best_netto}. "
                f"{best_mwh} kauft den billigsten Strom, verliert ihn aber über Zuschläge und Rufbereitschaft; "
                "darum ist die Nettoersparnis in € das Erfolgsmaß.\n")

    fig, ax = plt.subplots(figsize=(10, 5.8))
    x = range(len(REIHE))
    farbe = ["#9c9c9c" if h == sq else "#257de0" if h == fest else "#c9d3de" for h in REIHE]
    ax.bar(x, prof["mittel"], color=farbe, width=0.62, zorder=2)
    ax.errorbar(x, prof["mittel"], yerr=[prof["mittel"] - prof["q25"], prof["q75"] - prof["mittel"]],
                fmt="none", ecolor="#0c2435", elinewidth=1.4, capsize=6, zorder=3)
    for i, h in enumerate(REIHE):
        ax.text(i, prof.loc[h, "q75"] + 3, de(prof.loc[h, "mittel"], 1), ha="center", fontsize=16,
                color="#0c2435", fontweight="bold" if h in (sq, fest) else "normal")
    ax.set_xticks(list(x), [f"{h} Uhr" + ("\nheute" if h == sq else f"\na1 fest" if h == fest else "")
                            for h in REIHE], fontsize=16)
    ax.set_ylabel("Ø Day-Ahead-Preis des 2-h-Blocks, €/MWh", fontsize=16)
    ax.set_xlabel("Startstunde der Reinigung (Block 2 h)", fontsize=16)
    ax.set_ylim(0, prof["q75"].max() * 1.12)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0)))
    ax.tick_params(labelsize=16)
    fig.text(0.01, 0.01, f"Balken = Mittel, Strich = mittlere 50 % der Nächte · {ab:%m/%Y}–{n['nacht'].max():%m/%Y}, "
             "ohne 2022 · Daten: SMARD (CC BY 4.0)", fontsize=13, color="#627384")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(pfad("ergebnisse", "grafiken", "24_preisprofil_nacht.png"), dpi=200)
    plt.close(fig)
    grafik_stoerung()
    grafik_regime()
    ew = grafik_matrix(reg)
    bs = pd.read_csv(pfad("ergebnisse", "methode_bootstrap.csv"))
    besser = int((bs[["a1", "a2", "a3"]].max(axis=1) > 0).sum())
    mc = pd.read_csv(pfad("ergebnisse", "pruefung_monte_carlo.csv"))
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## Folie 4: Ankereffekt\n\n- Spanne statt fester Zahl (Monte-Carlo über alle unsicheren Annahmen, nicht Bootstrap): a1 5–95 % {de(mc['a1'].quantile(0.05) / 1000, 1)} "
                f"bis {de(mc['a1'].quantile(0.95) / 1000, 1)} T€ pro Jahr (pruefung_monte_carlo.csv, {de(len(mc))} Ziehungen).\n")
    wk = pd.read_csv(pfad("ergebnisse", "wahrscheinlichkeiten.csv"), index_col=0)
    m = pd.read_csv(pfad("ergebnisse", "matrix.csv"), index_col=0)
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## Folie 7: Ergebnismatrix und H₀\n\n"
                f"- H₀ (keine Alternative spart im Erwartungswert mehr als a0): In {de(besser)} von {de(len(bs))} "
                f"Bootstrap-Stichproben spart die beste Alternative mehr als a0 (Quelle: methode_bootstrap.csv).\n"
                f"- Täglich planen (a3) bringt im Erwartungswert {de(ew['a1'] - ew['a3'])} € pro Jahr weniger als a1 "
                f"({de(ew['a3'])} statt {de(ew['a1'])} €); a1 und a2 dominieren a3 in jedem Regime.\n"
                f"- Auf den Folien in T€: a1 {de(ew['a1'] / 1000, 1)}, a2 {de(ew['a2'] / 1000, 1)}, "
                f"a3 {de(ew['a3'] / 1000, 1)}, Abstand a1 − a3 {de((ew['a1'] - ew['a3']) / 1000, 1)} T€.\n"
                f"- Wahrscheinlichkeiten (wahrscheinlichkeiten.csv): "
                + ", ".join(f"{z} {de(r.p, 3)} ({int(r.wochen)} von {wk['wochen'].sum()} Wochen)" for z, r in wk.iterrows())
                + f"; Summe {de(wk['p'].sum(), 3)}. Mit auf zwei Stellen gerundeten p ergäbe sich für a1 "
                f"{de((m.loc['a1', list(wk.index)] * wk['p'].round(2)).sum() / 1000, 1)} T€, mit drei Stellen "
                f"{de((m.loc['a1', list(wk.index)] * wk['p'].round(3)).sum() / 1000, 1)} T€; gerechnet wird ungerundet "
                f"(A 15 zeigt die Brüche).\n")
    wahl, ant = grafik_regeln()
    assert ant[["a3", "a0"]].to_numpy().sum() == 0, "Folie 8: Fußnote „a0 und a3: 0 %“ stimmt nicht mehr"
    n1, n2 = int((wahl == "a1").sum()), int((wahl == "a2").sum())
    rt = pd.read_csv(pfad("ergebnisse", "regeln.csv"), index_col=0)
    mn, mx = rt["Maximin"], rt["Maximax"]
    lam = (mn["a2"] - mn["a1"]) / ((mx["a1"] - mn["a1"]) - (mx["a2"] - mn["a2"]))
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## Folie 8: Entscheidungsregeln\n\n"
                f"- Mit allen Daten wählen {n1} von {len(wahl)} Regeln a1 fest, {n2} a2 wöchentlich "
                f"(a2: {', '.join(wahl[wahl == 'a2'].index)}).\n"
                f"- Stabil im Bootstrap (≥ 95 % gleiche Wahl): "
                f"{', '.join(ant[ant[['a1', 'a2']].max(axis=1) >= 0.95].index)}; alle anderen schwanken.\n"
                f"- Hurwicz-Kipppunkt λ* = {de(lam, 2)} (Schnitt der Hurwicz-Geraden von a1 und a2; regeln.md: 3 Stellen).\n")
    evpi, prognose, bereitschaft, kipp = grafik_information(p, reg)
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## Folie 9: Wert der Information\n\n"
                f"- EVPI (Preisregime der Woche vorher kennen): {de(evpi)} € pro Jahr = "
                f"{pct(evpi / reg['a1'], 1)} der erwarteten Ersparnis von a1.\n"
                f"- Perfekte Nachtpreis-Prognose (a3 statt a1, nur Strom): {de(prognose)} € pro Jahr; "
                f"Rufbereitschaft kostet {de(bereitschaft)} € pro Jahr ({de(bereitschaft / prognose, 1)}-fach).\n"
                f"- Tägliche Planung lohnt erst bei einer Bereitschaft unter {pct(kipp, 1)} des Stundensatzes "
                f"(angesetzt {pct(p['aktionen']['a3_bereitschaft_anteil'], 1)}).\n")
    summe = grafik_ziele()
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write("\n## Folie 10: Mehrere Ziele\n\n- AHP-Nutzwert (Summe der Beiträge, ziele_beitraege.csv): "
                + ", ".join(f"{a} {de(v, 3)}" for a, v in summe.sort_values(ascending=False).items())
                + ". Gleiche Werte wie ziele.md C.\n")
    w_stern, w_ahp = grafik_kipp()
    jahre = open(pfad("ergebnisse", "pruefung.md"), encoding="utf-8").read().split("### B1")[1].split("###")[0]
    beste = [z.strip().strip("|").split("|")[-1].strip() for z in jahre.splitlines() if z.startswith("| 20")]
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## Folie 11: Wann kippt die Wahl?\n\n"
                f"- 3 Uhr liegt vor 22 Uhr, sobald die Ersparnis mindestens {pct(w_stern, 1)} des Gewichts bekommt "
                f"(AHP-Vorschlag {pct(w_ahp, 1)}, Abstand {de((w_ahp - w_stern) * 100, 1)} Prozentpunkte).\n"
                f"- Beste Startstunde je Jahr (pruefung.md B1): {sum(b == f'{fest} Uhr' for b in beste)} von "
                f"{len(beste)} Jahren {fest} Uhr.\n")
    pilot = grafik_pilot()
    fm = pd.read_csv(pfad("ergebnisse", "fmea.csv")).sort_values("RPZ", ascending=False)
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## Folie 12: Umsetzung\n\n"
                f"- Pilot gegen direkt (pilot.csv): Erwartungswert {de(pilot.loc['B Pilot', 'erwartungswert_eur'])} "
                f"gegen {de(pilot.loc['A direkt', 'erwartungswert_eur'])} €; schlechtester Fall "
                f"{de(pilot.loc['B Pilot', 'schlechtester_fall_eur'])} gegen "
                f"{de(pilot.loc['A direkt', 'schlechtester_fall_eur'])} €.\n"
                f"- FMEA Rang 1: {fm.iloc[0]['fehlerart']} (RPZ {fm.iloc[0]['RPZ']}).\n"
                f"- In T€: Pilot {de(pilot.loc['B Pilot', 'erwartungswert_eur'] / 1000, 1)}, direkt "
                f"{de(pilot.loc['A direkt', 'erwartungswert_eur'] / 1000, 1)}; schlechtester Fall "
                f"{de(pilot.loc['B Pilot', 'schlechtester_fall_eur'] / 1000, 1)} gegen "
                f"{de(pilot.loc['A direkt', 'schlechtester_fall_eur'] / 1000, 1)} T€; Pilot lohnt ab q* = "
                f"{pct(pilot.loc['B Pilot', 'q_stern'], 1)} Problemwahrscheinlichkeit.\n")
    warn, n_warn, n_rueck, n_wo = grafik_steuerung(p)
    grafik_schluss(reg)
    grafik_schluss(reg, bericht=True)
    szt = pd.read_csv(pfad("ergebnisse", "steuerung_szenarien.csv"), index_col=0)
    with open(pfad("ergebnisse", "folien.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## Folie 13: Steuerung\n\n"
                f"- Rückwirkend {n_wo} Wochen: {n_warn} Warnungen (< {de(warn)} €), {n_rueck} Rücknahmen.\n"
                f"- Nachttal kehrt sich um: Verlust mit Regel {de(szt.loc['Tal kehrt sich um', 'verlust_mit_regel'])} € "
                f"statt {de(szt.loc['Tal kehrt sich um', 'verlust_ohne_regel'])} € (steuerung_szenarien.csv), in T€ "
                f"{de(szt.loc['Tal kehrt sich um', 'verlust_mit_regel'] / 1000, 1)} statt "
                f"{de(szt.loc['Tal kehrt sich um', 'verlust_ohne_regel'] / 1000, 1)}.\n")
    print(open(pfad("ergebnisse", "folien.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
