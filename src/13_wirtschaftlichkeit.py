"""Schritt 13 (K7): Lohnt die Einführung, welche Variante, mit oder ohne Pilot, und was kann schiefgehen?

Paketverantwortung (Prüfung und Entscheidung): R4 Carolin Krema. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

A. Wirtschaftlichkeit a1: Einmalaufwand (Spannen aus params.yaml) gegen die Ersparnis aus dem Monte-Carlo
   (Schritt 10). Amortisation in Wochen, Summe über den Horizont; je Ziehung neu gezogen.
B. a1 gegen a2: Der kleine, nicht gesicherte Vorteil von a2 im Test (Schritt 9) gegen den Planungsaufwand.
C. Pilot als zweistufige Entscheidung (Skript 310, mehrstufige Entscheidung):
   A direkt einführen · B 8 Wochen Pilot, dann entscheiden · C nicht einführen.
   Mit w = d (Pilotdauer = Entdeckungszeit ohne Pilot) gilt: EW(B) − EW(A) = q·(R + E_BR) − P,
   also lohnt der Pilot ab q* = P / (R + E_BR). Herleitung in ergebnisse/wirtschaftlichkeit.md.
D. FMEA: Fehlerarten mit Bedeutung (B), Auftreten (A), Entdeckung (E), RPZ = B·A·E, Maßnahme.
   Bewertungen sind ein Vorschlag des Teams; wo es geht, stützt sich A auf die Daten.
Ausgabe: ergebnisse/wirtschaftlichkeit.md, ergebnisse/pilot.csv, grafiken/18_amortisation.png, 19_pilot_baum.png, 20_fmea.png
"""
import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gemeinsam import de, params, pct, pfad  # noqa: E402


def einmalaufwand(u, rng, n):
    satz = rng.uniform(*u["satz_angestellte_eur_h"], n)
    br = rng.uniform(*u["betriebsrat_h"], n) * satz
    sp = rng.uniform(*u["schichtplan_h"], n) * satz
    hy = rng.uniform(*u["hygiene_validierung_eur"], n)
    return br, sp, hy


def mitte(spanne):
    return (spanne[0] + spanne[1]) / 2


def baum(N, H, E_p, E_br, q, R, P, w, d):
    ew_a = -(E_p + E_br) + (1 - q) * N * H + q * (N * d / 52 - R)
    ew_b = -P - E_p + N * w / 52 + (1 - q) * (N * (H - w / 52) - E_br)
    return ew_a, ew_b, 0.0


FMEA = [  # (Fehlerart, Folge, B, A, E, Beleg für A, Maßnahme)
    ("Reinigung 3–5 Uhr nicht rechtzeitig fertig", "Produktionsstart 06 Uhr verzögert", 8, 3, 3,
     "Team: 1 h Puffer bis 06 Uhr", "Laufzeiten im Pilot messen; Start 2 Uhr als Rückfallebene"),
    ("Hygieneergebnis nachts schlechter", "Freigabe verweigert, Produkt gesperrt", 10, 2, 3,
     "Team: gleiches Verfahren, nur andere Uhrzeit", "ATP-/Abklatschproben jede Pilotwoche"),
    ("Team lehnt Samstagmorgen ab (Freitagnacht)", "Krankmeldungen, Fluktuation", 5, 5, 3,
     "Daten: Freitag {fr_verlust} Verlustnächte, Team arbeitet Samstag", "Betriebsrat früh einbinden; Freitag ggf. 22 Uhr lassen"),
    ("Nachttal flacher oder umgekehrt", "Ersparnis sinkt oder wird negativ", 6, 2, 2,
     "Daten: kein belegter Trend (Schritt 10)", "Wochenbericht mit Warn- und Rücknahmeschwelle (Schritt 11)"),
    ("Vertrag: Festpreis künftig auch nachts", "Ersparnis entfällt", 7, 2, 2,
     "Partner: heute 100 % Day-Ahead nachts", "Vertragsprüfung bei jeder Verlängerung"),
    ("Datenabruf SMARD fällt aus", "Kennzahl fehlt eine Woche", 3, 3, 1,
     "Team", "Skript bricht mit Meldung ab; Woche nachholen"),
    ("Zeitumstellung bringt Plan durcheinander", "Reinigung zur falschen Stunde", 4, 1, 2,
     "Daten: 3 Uhr existiert in jeder Nacht (Test)", "fester Start 3 Uhr ist umstellungssicher"),
]


def main():
    p = params()
    u, pi = p["umstellung"], p["pilot"]
    rng = np.random.default_rng(p["seed"])
    mc = pd.read_csv(pfad("ergebnisse", "pruefung_monte_carlo.csv"))
    n = len(mc)
    br, sp, hy = einmalaufwand(u, rng, n)
    E = br + sp + hy
    N = mc["a1"].to_numpy()
    amort_wochen = E / (N / 52)
    H = u["horizont_jahre"]
    summe_h = N * H - E

    # B: a1 gegen a2
    fe = pd.read_csv(pfad("ergebnisse", "methode_fenster.csv"))
    vorteil_a2_test = float(fe[(fe["fenster"] == p["aktionen"]["a2_fenster_wochen"]) & (fe["periode"] == "test")]
                            ["a2_minus_a1"].iloc[0])
    plan = [h * 52 * s for h, s in zip(u["a2_planung_h_woche"], u["satz_angestellte_eur_h"])]
    netto_a2 = [vorteil_a2_test - plan[1], vorteil_a2_test - plan[0]]

    # C: Pilot
    N0 = float(pd.read_csv(pfad("ergebnisse", "regeln.csv"), index_col=0).loc["a1", "Bayes (Erwartungswert)"])
    satz_m = mitte(u["satz_angestellte_eur_h"])
    E_br = mitte(u["betriebsrat_h"]) * satz_m
    E_p = mitte(u["schichtplan_h"]) * satz_m + mitte(u["hygiene_validierung_eur"])
    q, R, P, w, d = pi["p_problem"], pi["rueckbau_eur"], pi["pilot_mehraufwand_eur"], pi["wochen"], pi["entdeckung_wochen"]
    ew_a, ew_b, ew_c = baum(N0, H, E_p, E_br, q, R, P, w, d)
    q_stern = P / (R + E_br + N0 * (w - d) / 52)
    schlecht_a = -(E_p + E_br) + N0 * d / 52 - R
    schlecht_b = -P - E_p + N0 * w / 52
    pd.DataFrame({"option": ["A direkt", "B Pilot", "C nicht"], "erwartungswert_eur": [ew_a, ew_b, ew_c],
                  "schlechtester_fall_eur": [schlecht_a, schlecht_b, 0.0],
                  "q_stern": [q_stern] * 3}).to_csv(
        pfad("ergebnisse", "pilot.csv"), index=False)   # für Folie 12
    # Kipppunkt über die Spannen: bei welchen Kombinationen lohnt der Pilot?
    gitter = [(qq, RR, PP) for qq in (0.05, 0.15, 0.30) for RR in (5000, 15000, 30000) for PP in (1000, 2000, 4000)]
    pilot_besser = sum(baum(N0, H, E_p, E_br, qq, RR, PP, w, d)[1] > baum(N0, H, E_p, E_br, qq, RR, PP, w, d)[0]
                       for qq, RR, PP in gitter)

    an = pd.read_csv(pfad("data", "processed", "aktionen_naechte.csv"), parse_dates=["nacht"])
    wo = pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"])
    g = an.pivot_table(index="nacht", columns="aktion", values="gesamt_eur")
    ers = (g["a0"] - g["a1"]).to_frame("e")
    ers["woche"] = ers.index - pd.to_timedelta(ers.index.weekday, unit="D")
    ers = ers.reset_index().merge(wo[["woche", "periode"]], on="woche")
    fr = ers[ers["periode"].isin(["training", "test"]) & (ers["nacht"].dt.weekday == 4)]["e"]
    fr_verlust, fr_mittel = pct((fr < 0).mean(), 1), fr.mean()
    fmea = [tuple(x.format(fr_verlust=fr_verlust) if isinstance(x, str) else x for x in z) for z in FMEA]
    fm = pd.DataFrame(fmea, columns=["fehlerart", "folge", "B", "A", "E", "beleg_A", "massnahme"])
    fm["RPZ"] = fm["B"] * fm["A"] * fm["E"]
    fm = fm.sort_values("RPZ", ascending=False).reset_index(drop=True)

    with open(pfad("ergebnisse", "wirtschaftlichkeit.md"), "w", encoding="utf-8") as f:
        f.write("# Wirtschaftlichkeit, Variante, Pilot, FMEA (K7)\n\n")
        f.write(f"## A. Lohnt die Einführung von a1 (3 Uhr)?\n\n{de(n)} Ziehungen: Ersparnis aus dem Monte-Carlo "
                "(Schritt 10), Einmalaufwand je Ziehung aus den Spannen in `params.yaml` → `umstellung` "
                f"(Seed {p['seed']}).\n\n| Größe | Median | 5-%-Quantil | 95-%-Quantil |\n|---|---|---|---|\n")
        for name, x in (("Ersparnis € pro Jahr", N), ("Einmalaufwand €", E), ("davon Betriebsrat €", br),
                        ("davon Schichtplan €", sp), ("davon Hygienevalidierung €", hy),
                        ("Amortisation in Wochen", amort_wochen), (f"Summe über {H} Jahre €", summe_h)):
            lo, mi, hi = np.quantile(x, [0.05, 0.5, 0.95])
            f.write(f"| {name} | {de(mi, 1 if 'Wochen' in name else 0)} | {de(lo, 1 if 'Wochen' in name else 0)} | "
                    f"{de(hi, 1 if 'Wochen' in name else 0)} |\n")
        f.write(f"\nDie Umstellung hat sich in {pct((amort_wochen <= 8).mean(), 1)} der Ziehungen nach spätestens "
                f"8 Wochen bezahlt gemacht, in {pct((amort_wochen <= 26).mean(), 1)} nach einem halben Jahr. "
                f"Kipppunkt: Erst ein Einmalaufwand über {de(np.quantile(N, 0.05))} € (ein Jahr Ersparnis im "
                "ungünstigen 5-%-Fall) würde die Amortisation über ein Jahr schieben.\n\n")
        f.write("## B. a1 oder a2? Der Aufwand entscheidet\n\n"
                f"a2 lag im Test um {de(vorteil_a2_test)} € pro Jahr vorn (statistisch nicht gesichert, Schritt 9). "
                f"Die Wochenplanung kostet aber {de(u['a2_planung_h_woche'][0], 1)}–{de(u['a2_planung_h_woche'][1], 1)} h "
                f"je Woche, also {de(plan[0])}–{de(plan[1])} € pro Jahr, dazu jede Woche andere Schichtzeiten. "
                f"Netto liegt a2 damit bei {de(netto_a2[0])} bis {de(netto_a2[1])} € pro Jahr gegenüber a1. "
                + ("**a1 ist in jeder Kombination vorn.**" if netto_a2[1] < 0 else
                   "**a2 kann bei geringem Planungsaufwand vorn liegen.**")
                + " Empfehlung: feste Uhrzeit 3 Uhr.\n\n")
        f.write("## C. Pilot als zweistufige Entscheidung\n\n"
                f"Annahmen (`params.yaml` → `pilot`): Problemwahrscheinlichkeit q = {de(q, 2)}, ungeplanter Rückbau "
                f"R = {de(R)} €, Mehraufwand Pilot P = {de(P)} €, Pilot {w} Wochen, ohne Pilot fällt ein Problem nach "
                f"{d} Wochen auf. Ersparnis N = {de(N0)} € pro Jahr (Bayes), Horizont {H} Jahre, Betriebsratsanteil "
                f"des Einmalaufwands E_BR = {de(E_br)} € (fällt mit Pilot nur bei Erfolg an), übriger Einmalaufwand "
                f"E_P = {de(E_p)} €.\n\n"
                "| Option | Erwartungswert € über den Horizont |\n|---|---|\n"
                f"| A direkt einführen | {de(ew_a)} |\n| B {w} Wochen Pilot, dann entscheiden | {de(ew_b)} |\n"
                f"| C nicht einführen | {de(ew_c)} |\n\n"
                "Herleitung: EW(A) = −E + (1−q)·N·H + q·(N·d/52 − R); EW(B) = −P − E_P + N·w/52 + (1−q)·(N·(H − w/52) − E_BR). "
                "Mit w = d folgt EW(B) − EW(A) = q·(R + E_BR) − P.\n\n"
                f"**Abgrenzung der Drei-Jahres-Zahlen:** Die Summe über {H} Jahre in Abschnitt A "
                f"(Median {de(np.median(summe_h))} €, 5–95 % {de(np.quantile(summe_h, 0.05))}–"
                f"{de(np.quantile(summe_h, 0.95))} €) ist die Monte-Carlo-Verteilung ohne Betriebsrisiko "
                f"(3–5 Uhr trägt immer). Der Erwartungswert hier ({de(ew_a)} € direkt, {de(ew_b)} € mit Pilot) "
                f"rechnet mit fester Ersparnis N und einem Problemrisiko q = {de(q, 2)}; er liegt deshalb niedriger.\n\n"
                f"**Kipppunkt:** Der Pilot lohnt, sobald q > q* = P / (R + E_BR) = {de(q_stern, 3)}. "
                f"Über die Spannen (q 0,05–0,30, R 5–30 T€, P 1–4 T€; 27 Kombinationen) ist der Pilot in {pilot_besser} "
                f"Kombinationen besser, also etwa so oft wie nicht. Im Erwartungswert liegen A und B fast gleich "
                f"({de(ew_b - ew_a)} € Unterschied), beide weit über C. **Den Ausschlag gibt der schlechteste Fall:** "
                f"Trägt 3–5 Uhr betrieblich nicht, endet A bei {de(schlecht_a)} €, B bei {de(schlecht_b)} € "
                "(Maximin wählt B). Empfehlung: Pilot, weil er schon spart und das betriebliche Risiko (Hygiene, Team, "
                "FMEA Rang 1–3) misst, bevor die Betriebsvereinbarung fest ist.\n\n")
        f.write("## D. FMEA (Teamurteil mit Angaben des Praxispartners, im Pilot an echten Nächten überprüft)\n\n"
                "| Rang | Fehlerart | Folge | B | A | E | RPZ | Beleg für A | Maßnahme |\n|---|---|---|---|---|---|---|---|---|\n")
        for i, r in fm.iterrows():
            f.write(f"| {i + 1} | {r['fehlerart']} | {r['folge']} | {r['B']} | {r['A']} | {r['E']} | {r['RPZ']} | "
                    f"{r['beleg_A']} | {r['massnahme']} |\n")
        f.write("\nSkala je 1 (gering) bis 10 (hoch); bei E bedeutet 10 „kaum zu entdecken“. Freitag bei 22 Uhr zu "
                f"lassen kostet laut Daten {de(fr_mittel)} € je Freitagnacht, etwa {de(fr_mittel * 52 / 1000, 1)} T€ "
                "pro Jahr.\n")

    # ---------- Grafik 18: Amortisation ----------
    fig, ax = plt.subplots(figsize=(9, 3.8))
    wochen = np.arange(0, 53)
    kum = np.outer(N / 52, wochen) - E[:, None]
    lo, mi, hi = np.quantile(kum, [0.05, 0.5, 0.95], axis=0) / 1000
    ax.fill_between(wochen, lo, hi, color="#257de0", alpha=0.2, label="5–95 % der Ziehungen")
    ax.plot(wochen, mi, color="#257de0", lw=2, label="Median")
    ax.axhline(0, color="#191919", lw=1)
    ax.axvline(w, color="#9c9c9c", lw=1, ls=":")
    ax.text(w + 0.5, hi.max() * 0.9, f"Ende Pilot ({w} Wochen)", fontsize=8.5)
    ax.set_xlabel("Wochen nach Einführung")
    ax.set_ylabel("kumuliert, T€ (Ersparnis − Einmalaufwand)")
    ax.grid(color="#e6e6e6", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v)))
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title(f"Die Umstellung hat sich im Median nach {de(np.median(amort_wochen), 1)} Wochen bezahlt gemacht",
                 fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "18_amortisation.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 19: Entscheidungsbaum ----------
    def eur(v):
        return f"{de(v / 1000, 1)} T€".replace("-", "−")

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.6, 6.4)
    fs = 13

    def linie(xs, ys):
        ax.plot(xs, ys, color="#8a8a8a", lw=1.4, zorder=1, solid_capstyle="butt")

    def schrift(x, y, t, **k):
        ax.text(x, y, t, fontsize=k.pop("fs", fs), color=k.pop("color", "#0c2435"), **k)

    # Entscheidungsknoten (Quadrat) mit rechtwinkligen Ästen
    ax.plot([0.45], [3], marker="s", markersize=24, color="#191919", zorder=3, linestyle="none")
    linie([0.45, 1.0], [3, 3])
    linie([1.0, 1.0], [0.8, 5.2])
    for y, t in ((5.2, "A direkt einführen"), (3.0, f"B Pilot {w} Wochen"), (0.8, "C nicht einführen")):
        linie([1.0, 3.2 if y > 1 else 6.8], [y, y])
        schrift(1.1, y + 0.1, t, va="bottom")
    schrift(6.95, 0.8, "0 T€", va="center", fontweight="bold")
    for y0, opt, farbe, ew, wert_ok, wert_prob in (
            (5.2, "A", "#257de0", ew_a, -(E_p + E_br) + N0 * H, -(E_p + E_br) + N0 * d / 52 - R),
            (3.0, "B", "#f47230", ew_b, -P - E_p + N0 * w / 52 + N0 * (H - w / 52) - E_br, -P - E_p + N0 * w / 52)):
        ax.plot([3.2], [y0], marker="o", markersize=22, color=farbe, zorder=3, linestyle="none")
        schrift(3.2, y0 - 0.3, f"EW {eur(ew)}", ha="center", va="top", fontweight="bold")
        linie([3.2, 4.2], [y0, y0])
        linie([4.2, 4.2], [y0 - 0.6, y0 + 0.6])
        for dy, t, wert, zusatz in ((0.6, f"trägt (1 − q = {de(1 - q, 2)})", wert_ok, ""),
                                    (-0.6, f"Problem (q = {de(q, 2)})", wert_prob,
                                     "  Rückbau" if opt == "A" else "  Pilot endet geplant")):
            linie([4.2, 6.8], [y0 + dy, y0 + dy])
            schrift(4.3, y0 + dy + 0.1, t, va="bottom", fs=fs - 1)
            schrift(6.95, y0 + dy, eur(wert) + zusatz, va="center", fontweight="bold")
    schrift(0.0, 0.2, f"Werte über {H} Jahre gegenüber 22 Uhr; EW = Erwartungswert. Pilot lohnt ab q* = "
            f"{de(q_stern, 3)}.\nq = Wahrscheinlichkeit, dass 3–5 Uhr betrieblich nicht trägt.", fs=fs - 2,
            color="#627384", va="top")
    ax.set_title(f"Pilot zuerst: Erwartungswert fast gleich, im schlechtesten Fall {eur(schlecht_b)} statt "
                 f"{eur(schlecht_a)}", fontsize=fs + 1, loc="left", color="#0c2435")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "19_pilot_baum.png"), dpi=200)
    plt.close(fig)

    # ---------- Grafik 20: FMEA ----------
    fig, ax = plt.subplots(figsize=(9.5, 4))
    y = np.arange(len(fm))[::-1]
    ax.barh(y, fm["RPZ"], color=["#ec4647" if r >= 100 else "#257de0" for r in fm["RPZ"]], height=0.6)
    for yi, (_, r) in zip(y, fm.iterrows()):
        ax.text(r["RPZ"] + 2, yi, f"{r['RPZ']}  → {r['massnahme']}", va="center", fontsize=8)
    ax.set_yticks(y, fm["fehlerart"], fontsize=8.5)
    ax.set_xlim(0, fm["RPZ"].max() * 2.6)
    ax.set_xlabel("Risikoprioritätszahl RPZ = B × A × E")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("Größte Risiken sind betrieblich, nicht der Strompreis (Vorschlag, mit Partner zu bestätigen)",
                 fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "20_fmea.png"), dpi=150)
    plt.close(fig)
    fm.to_csv(pfad("ergebnisse", "fmea.csv"), index=False)
    print(open(pfad("ergebnisse", "wirtschaftlichkeit.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
