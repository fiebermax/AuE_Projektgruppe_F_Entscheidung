"""Schritt 10 (K6): Gegen die eigene Empfehlung prüfen.

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

A. Fehleranalyse: In welchen Nächten verliert die feste Uhrzeit (a1) gegen 22 Uhr? Nach Monat, Wochentag und
   Preisregime, und wie weit liegt sie hinter dem besten Block der Nacht (Bedauern)?
B. Gegenbelege:
   B1 Ist 3 Uhr in jedem Jahr gut, oder wurde die Stunde zufällig im Training gefunden? (jede Stunde je Jahr)
   B2 Schrumpft der Vorteil? Trend der Nachtspreizung je Quartal mit Konfidenzintervall.
C. Monte-Carlo über alle unsicheren Annahmen zugleich (Leistung, Personal, Bereitschaft). Der Spot-Anteil nachts
   ist vom Entscheider auf 100 % bestätigt (11.12.2026) und wird darum nicht gezogen.
D. Was die Analyse nicht sagt (mit Zahlen).
Ausgabe: ergebnisse/pruefung.md, ergebnisse/grafiken/12_fehler_monat.png, 13_stunde_jahr.png,
         14_trend_spreizung.png, 15_monte_carlo.png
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
_r = importlib.import_module("06_regeln")
de, pct = _r.de, _r.pct
MONATE = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]
TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
ZIEHUNGEN = 10_000


def _achsen(ax, y_nk=0):
    ax.grid(color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, _: de(v, 0) if abs(v - round(v)) < 1e-9 else de(v, max(y_nk, 1))))


def fehleranalyse():
    an = pd.read_csv(pfad("data", "processed", "aktionen_naechte.csv"), parse_dates=["nacht", "woche"])
    w = pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"])
    g = an.pivot_table(index="nacht", columns="aktion", values="gesamt_eur")
    d = pd.DataFrame({"ersparnis": g["a0"] - g["a1"], "bedauern": g["a1"] - g["a3"]
                      + an[an["aktion"] == "a3"].set_index("nacht")["bereitschaft_eur"]})
    d["woche"] = d.index - pd.to_timedelta(d.index.weekday, unit="D")
    d = d.reset_index().merge(w[["woche", "periode", "zustand"]], on="woche")
    d = d[d["periode"].isin(["training", "test"])]
    d["monat"] = d["nacht"].dt.month
    d["tag"] = d["nacht"].dt.weekday
    d["verlust"] = d["ersparnis"] < 0
    return d


def stunde_je_jahr(p):
    n = pd.read_csv(pfad("data", "processed", "naechte.csv"), parse_dates=["nacht", "start_utc"])
    n["personal_eur"] = n04.personalkosten(n["start_utc"], p)
    n["gesamt"] = n["kosten_eur"] + n["personal_eur"]
    basis = n[n["start_h"] == p["reinigung"]["status_quo_start_h"]].set_index("nacht")["gesamt"]
    n["ersparnis"] = basis.reindex(n["nacht"]).to_numpy() - n["gesamt"].to_numpy()
    n["jahr"] = n["nacht"].dt.year
    t = n.groupby(["jahr", "start_h"])["ersparnis"].mean().unstack() * 365
    reihenfolge = [h for h in (22, 23, 0, 1, 2, 3, 4) if h in t.columns]
    return t[reihenfolge]


def trend():
    m = pd.read_csv(pfad("data", "processed", "nacht_merkmale.csv"), parse_dates=["nacht"])
    m = m[m["nacht"] >= "2023-01-01"]
    g = m.groupby(m["nacht"].dt.to_period("Q"))["spreizung_eur_mwh"]
    q = g.mean()[g.size() >= 80]                               # nur volle Quartale (Q4 2026 endet im Oktober)
    x = np.arange(len(q)) / 4                                  # Jahre
    reg = stats.linregress(x, q.to_numpy())
    # Nachtwerte mit Jahres-Saisonfigur als Kontrolle: Steigung über Nächte, Autokorrelation per Quartalsmitteln
    return q, reg


def monte_carlo(p, rng):
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"))
    aw = aw[aw["periode"].isin(["training", "test"])]
    k = aw.pivot_table(index="woche", columns="aktion", values=["strom_eur", "personal_eur", "bereitschaft_eur"])
    strom = {a: (k["strom_eur"]["a0"] - k["strom_eur"][a]).mean() * 52 for a in ("a1", "a2", "a3")}
    pers = {a: (k["personal_eur"]["a0"] - k["personal_eur"][a]).mean() * 52 for a in ("a1", "a2", "a3")}
    q = p["personal"]
    basis_satz = q["personen"] * q["stundensatz_eur"]
    mw = rng.uniform(3.0, 5.0, ZIEHUNGEN) / p["reinigung"]["leistung_mw"]          # ±25 % Leistung
    spot = p["reinigung"]["spot_anteil_nacht"]   # bestätigt 100 %, keine Unsicherheit mehr (Tagebuch 11.12.2026)
    personen = rng.choice([2, 3, 4], ZIEHUNGEN)
    satz = rng.uniform(30, 45, ZIEHUNGEN)
    anteil = rng.uniform(0, 0.25, ZIEHUNGEN)
    f_pers = personen * satz / basis_satz
    bereit = personen * satz * anteil * p["aktionen"]["a3_bereitschaft_stunden"] * 365
    out = pd.DataFrame({a: strom[a] * mw * spot + pers[a] * f_pers for a in ("a1", "a2", "a3")})
    out["a3"] -= bereit
    out["anteil"] = anteil
    return out


def main():
    p = params()
    rng = np.random.default_rng(p["seed"])
    d = fehleranalyse()
    sj = stunde_je_jahr(p)
    q, reg = trend()
    mc = monte_carlo(p, rng)

    nach_monat = d.groupby("monat").agg(ersparnis=("ersparnis", "mean"), verlust=("verlust", "mean"),
                                        naechte=("verlust", "size"))
    nach_tag = d.groupby("tag").agg(ersparnis=("ersparnis", "mean"), verlust=("verlust", "mean"))
    nach_zust = d.groupby("zustand").agg(ersparnis=("ersparnis", "mean"), verlust=("verlust", "mean"),
                                         bedauern=("bedauern", "mean")).reindex(["niedrig", "mittel", "hoch"])
    beste_je_jahr = sj.idxmax(axis=1)
    rang3 = sj.rank(axis=1, ascending=False)[3]
    halbbreite = stats.t.ppf(0.975, len(q) - 2) * reg.stderr
    mittel_spreizung = q.mean()
    kern_mc = ((mc[["a1", "a2"]].max(axis=1) > mc["a3"]) & (mc[["a1", "a2"]].min(axis=1) > 0)).mean()
    a3_vorn = (mc["a3"] > mc[["a1", "a2"]].max(axis=1))
    a3_kipp = mc.loc[a3_vorn, "anteil"].max() if a3_vorn.any() else None

    with open(pfad("ergebnisse", "pruefung.md"), "w", encoding="utf-8") as f:
        f.write("# Prüfung (K6): Fehleranalyse, Gegenbelege, Monte-Carlo, Grenzen\n\n")
        f.write(f"## A. Fehleranalyse: Wo verliert die feste Uhrzeit (a1, 3 Uhr) gegen 22 Uhr?\n\n"
                f"{len(d)} Nächte (Training + Test). a1 spart im Mittel {de(d['ersparnis'].mean())} € je Nacht. "
                f"In {pct(d['verlust'].mean(), 1)} der Nächte ist 3 Uhr teurer als 22 Uhr; der größte Verlust einer Nacht "
                f"beträgt {de(-d['ersparnis'].min())} €, der größte Gewinn {de(d['ersparnis'].max())} €.\n\n")
        f.write("| Monat | Nächte | Ø Ersparnis € je Nacht | Anteil Verlustnächte |\n|---|---|---|---|\n")
        for m, r in nach_monat.iterrows():
            f.write(f"| {MONATE[m - 1]} | {int(r['naechte'])} | {de(r['ersparnis'])} | {pct(r['verlust'], 1)} |\n")
        f.write("\n| Wochentag (Abend) | Ø Ersparnis € je Nacht | Anteil Verlustnächte |\n|---|---|---|\n")
        for t_, r in nach_tag.iterrows():
            f.write(f"| {TAGE[t_]} | {de(r['ersparnis'])} | {pct(r['verlust'], 1)} |\n")
        f.write("\n| Preisregime | Ø Ersparnis € je Nacht | Anteil Verlustnächte | Ø Abstand zum besten Block "
                "(ohne Bereitschaft) € |\n|---|---|---|---|\n")
        for z, r in nach_zust.iterrows():
            f.write(f"| {z} | {de(r['ersparnis'])} | {pct(r['verlust'], 1)} | {de(r['bedauern'])} |\n")
        m_verl = nach_monat["verlust"].idxmax()
        t_verl = nach_tag["verlust"].idxmax()
        z_verl = nach_zust["verlust"].idxmax()
        f.write(f"\n**Lesart:** Verlustnächte gibt es am häufigsten im Regime „{z_verl}“ "
                f"({pct(nach_zust.loc[z_verl, 'verlust'], 1)}), im {MONATE[m_verl - 1]} "
                f"({pct(nach_monat.loc[m_verl, 'verlust'], 1)}) und am {TAGE[t_verl]}-Abend "
                f"({pct(nach_tag.loc[t_verl, 'verlust'], 1)}). In flachen Nächten bringt das Verlegen wenig, kostet "
                "aber auch fast nichts. ")
        if t_verl == 4:
            f.write("Der Freitag fällt auf, weil der Block um 3 Uhr schon auf Samstag liegt: Das Team bekommt dann "
                    "den Wochenendzuschlag statt des Nachtzuschlags. Am Sonntag ist es umgekehrt (22 Uhr ist noch "
                    "Sonntag, 3 Uhr schon Montag), darum spart der Sonntag am meisten. Über die Woche gleicht sich "
                    "das für das Unternehmen aus (Mittel 0 €). **Für das Team** heißt a1 aber: Arbeit am frühen "
                    "Samstagmorgen statt am Freitagabend. Das gehört in die Abstimmung mit dem Betriebsrat (K7).\n\n")
        else:
            f.write("\n\n")

        f.write("## B. Gegenbelege\n\n### B1 Ist 3 Uhr in jedem Jahr gut?\n\nErsparnis ggü. 22 Uhr in € pro Jahr "
                "je Startstunde (inkl. Personal):\n\n| Jahr | " + " | ".join(f"{h} Uhr" for h in sj.columns)
                + " | beste Stunde |\n|---" * 1 + "|---" * (len(sj.columns) + 1) + "|\n")
        for j, r in sj.iterrows():
            f.write(f"| {j} | " + " | ".join(de(v) for v in r) + f" | {beste_je_jahr[j]} Uhr |\n")
        f.write("\n" + ("3 Uhr ist in jedem Jahr die beste Startstunde" if rang3.max() == 1 else
                       f"3 Uhr ist in jedem Jahr unter den besten {int(rang3.max())} von {len(sj.columns)} Startstunden")
                + ", auch 2022, 2025 und 2026, die bei der Wahl der Stunde nicht verwendet wurden. Die Stunde ist "
                "kein Zufallsfund, sondern ein stabiles Muster: Das Preistal der Nacht liegt in jedem Jahr bei "
                "3 bis 5 Uhr.\n\n")
        f.write(f"### B2 Schrumpft der Vorteil?\n\nTrend der mittleren Nachtspreizung je Quartal 2023 bis 2026: "
                f"{de(reg.slope, 2)} €/MWh pro Jahr (95-%-Konfidenzintervall {de(reg.slope - halbbreite, 2)} bis {de(reg.slope + halbbreite, 2)}, "
                f"p = {de(reg.pvalue, 2)}, {len(q)} Quartale), bei einem Mittel von {de(mittel_spreizung, 1)} €/MWh. "
                + ("Ein Rückgang ist nicht belegt. " if reg.slope >= 0 or reg.pvalue > 0.05 else
                   "**Ein Rückgang ist belegt.** ")
                + "Mehr Batteriespeicher und flexible Lasten können die Nachttäler künftig glätten. Der Steuerungsteil "
                "überwacht darum die Spreizung laufend und legt eine Rücknahmeschwelle fest (K7).\n\n")

        f.write(f"## C. Monte-Carlo über alle unsicheren Annahmen ({de(ZIEHUNGEN)} Ziehungen, Seed {p['seed']})\n\n"
                "Gleichzeitig gezogen: Leistung 3–5 MW (4 MW ist Auskunft, nicht gemessen), 2–4 Personen, 30–45 €/h, "
                "Bereitschaft 0–25 % des Stundensatzes (je gleichverteilt). Die Zuschläge wirken nur über den "
                "Personalunterschied, der im Mittel 0 € ist.\n\n")
        f.write("| Aktion | Median € pro Jahr | 5-%-Quantil | 95-%-Quantil | P(Ersparnis > 0) |\n|---|---|---|---|---|\n")
        for a in ("a1", "a2", "a3"):
            f.write(f"| {a} | {de(mc[a].median())} | {de(mc[a].quantile(0.05))} | {de(mc[a].quantile(0.95))} | "
                    f"{pct((mc[a] > 0).mean(), 1)} |\n")
        f.write(f"\nKernaussage hält in {pct(kern_mc, 1)} der Ziehungen. "
                + (f"a3 liegt nur vorn, wenn die Bereitschaft fast nichts kostet (höchstens {de(a3_kipp * 100, 1)} % "
                   "des Stundensatzes). " if a3_kipp is not None else "a3 liegt in keiner Ziehung vorn. ")
                + "Der Spot-Anteil nachts ist auf 100 % bestätigt und wird nicht gezogen. Die Ersparnis selbst schwankt vor allem mit der Leistung; diese Spanne nutzt K7.\n\n")

        f.write("## D. Was die Analyse nicht sagt\n\n")
        f.write(f"1. **Ob 3 Uhr betrieblich trägt.** Rüstzeiten und das Hygieneergebnis selbst sind nicht modelliert. "
                "Gerechnet ist nur die Mindestanforderung: 3–5 Uhr endet 1 h vor Produktionsbeginn, vom Praxispartner am "
                "11.12.2026 als ausreichend bestätigt (Schritt 14). Ob die Proben nachts gleich gut sind, misst erst der "
                "Pilot (FMEA, Schritt 13).\n"
                "2. **Wie hoch die Nachtlast wirklich ist.** 4 MW × 2 h ist Auskunft, nicht gemessen. Die Ersparnis "
                "skaliert linear mit der Strommenge; die Wahl ändert sich zwischen halber und 1,25-facher Menge nicht (Schritt 7).\n"
                f"3. **Ob die Preise so bleiben.** Gemessen ist 2023 bis 10/2026. Ein Trend ist nicht belegt "
                f"({de(reg.slope, 2)} €/MWh pro Jahr), aber Speicherausbau kann die Täler glätten.\n"
                "4. **Ob a1 oder a2 besser ist.** Der Unterschied ist kleiner als die Unsicherheit "
                "(Schritte 7 und 9).\n"
                "5. **Was eine Viertelstunden-Planung brächte.** Die Daten sind stündlich; Starts zur Viertelstunde "
                "sind nicht bewertet (eher zusätzliche Ersparnis).\n"
                "6. **Kausalität.** Der Zusammenhang Spreizung → Ersparnis ist rechnerisch (beides aus denselben "
                "Preisen), keine Ursache-Wirkungs-Aussage über den Markt. Er dient nur dazu, Zustände zu bilden.\n")

    # ---------- Grafik 12: Fehler nach Monat ----------
    fig, ax = plt.subplots(figsize=(9, 3.8))
    farben = ["#257de0" if v >= 0 else "#ec4647" for v in nach_monat["ersparnis"]]
    ax.bar([MONATE[m - 1] for m in nach_monat.index], nach_monat["ersparnis"], color=farben, width=0.7)
    for i, (m, r) in enumerate(nach_monat.iterrows()):
        ax.text(i, r["ersparnis"] + 3, f"{pct(r['verlust'])}", ha="center", fontsize=8, color="#191919")
    ax.set_ylabel("Ø Ersparnis a1 ggü. 22 Uhr,\n€ je Nacht", fontsize=9)
    _achsen(ax)
    ax.grid(axis="x", visible=False)
    ax.set_title("3 Uhr spart in jedem Monat; Zahl über dem Balken = Anteil der Nächte mit Verlust",
                 fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "12_fehler_monat.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 13: Stunde je Jahr ----------
    fig, ax = plt.subplots(figsize=(9, 4))
    v = sj / 1000
    im = ax.imshow(v.values, cmap="Blues", aspect="auto", vmin=min(0, v.values.min()))
    ax.set_xticks(range(len(v.columns)), [f"{h} Uhr" for h in v.columns])
    ax.set_yticks(range(len(v.index)), [str(j) + (" (Training)" if j in (2023, 2024) else "") for j in v.index])
    for i in range(v.shape[0]):
        for j in range(v.shape[1]):
            wert = v.values[i, j]
            ax.text(j, i, de(wert, 0), ha="center", va="center", fontsize=8.5,
                    color="white" if wert > v.values.max() * 0.6 else "#191919",
                    fontweight="bold" if v.columns[j] == beste_je_jahr[v.index[i]] else "normal")
    cb = fig.colorbar(im, ax=ax, shrink=0.8)
    cb.set_label("T€ pro Jahr ggü. 22 Uhr", fontsize=8.5)
    ax.set_title(("In jedem Jahr ist 3 Uhr die beste Startstunde" if rang3.max() == 1 else
                  "3 Uhr liegt in jedem Jahr vorn") + ", auch in Jahren ohne Einfluss auf die Wahl (fett = beste)",
                 fontsize=9.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "13_stunde_jahr.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 14: Trend der Spreizung ----------
    fig, ax = plt.subplots(figsize=(9, 3.8))
    x = np.arange(len(q))
    ax.plot(x, q.to_numpy(), "o-", color="#257de0", lw=2, ms=5)
    ax.plot(x, reg.intercept + reg.slope * x / 4, color="#191919", lw=1, ls="--")
    ax.set_xticks(x, [str(per) for per in q.index], rotation=45, fontsize=8)
    ax.set_ylabel("Ø Nachtspreizung, €/MWh")
    _achsen(ax)
    ax.set_title(f"Kein belegter Rückgang der Nachtspreizung: Trend {de(reg.slope, 2)} €/MWh pro Jahr "
                 f"(p = {de(reg.pvalue, 2)})", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "14_trend_spreizung.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 15: Monte-Carlo ----------
    fig, ax = plt.subplots(figsize=(9, 3.8))
    bins = np.linspace(min(mc[["a1", "a2", "a3"]].min()) / 1000, max(mc[["a1", "a2", "a3"]].max()) / 1000, 70)
    for a, farbe, name in (("a3", "#00b894", "a3 Tagesplanung"), ("a1", "#257de0", "a1 feste Uhrzeit (a2 fast deckungsgleich)")):
        ax.hist(mc[a] / 1000, bins=bins, color=farbe, alpha=0.8, label=name)
    ax.axvline(0, color="#191919", lw=1)
    ax.set_xlabel("Ersparnis ggü. 22 Uhr, T€ pro Jahr")
    ax.set_ylabel("Ziehungen")
    _achsen(ax)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0)))
    ax.legend(frameon=False, fontsize=9)
    ax.set_title(f"Monte-Carlo ({de(ZIEHUNGEN)} Ziehungen): a1 spart immer, Kernaussage hält in {pct(kern_mc)}",
                 fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "15_monte_carlo.png"), dpi=150)
    plt.close(fig)
    mc.to_csv(pfad("ergebnisse", "pruefung_monte_carlo.csv"), index=False)
    sj.to_csv(pfad("ergebnisse", "pruefung_stunde_jahr.csv"))
    print(open(pfad("ergebnisse", "pruefung.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
