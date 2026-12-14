"""Schritt 8 (K3): Verbessert unser eigenes Merkmal das Ergebnis messbar? Und was sagt der Ausreißer 2022?

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

A. Merkmalsvergleich mit Holdout-Fehler vorher/nachher
   Ein Zustand ist gut, wenn er Wochen mit ähnlichem Ergebnis zusammenfasst. Dann sagt jede Zelle der
   Ergebnismatrix etwas Verlässliches. Gemessen wird außerhalb der Stichprobe: Gruppengrenzen und Mittelwerte
   kommen nur aus dem Training 2023–24, geprüft wird an den Testwochen 2025–10/2026.
   Kandidaten: (0) kein Zustand, (1) Jahreszeit, (2) Preisniveau der Nacht (Terzile), (3) unser Merkmal
   Nachtspreizung (Terzile).
   Maß: RMSE der Wochenersparnis im Test und R²_oos = 1 − SSE(Merkmal) / SSE(kein Zustand).
   Unsicherheit der Gütekennzahl: Block-Bootstrap über die Testwochen (Blocklänge 4, 2.000 Stichproben, Seed)
   mit 95-%-Intervall für RMSE und R²_oos; H₀ (Max): R²_oos(Nachtspreizung) ≤ R²_oos(Jahreszeit), einseitiger
   Bootstrap-p-Wert (k + 1) / (B + 1).
   Prognostische Gegenprobe zum Zirkelschluss-Einwand: Zustand aus der Spreizung der letzten vollständigen
   Vorwoche (vor der Woche bekannt), Terzilgrenzen wieder nur aus dem Training, gleiches Holdout-Maß.
B. Ausreißer als Prozessinformation: Die Krise 2022 bleibt als eigener Zustand „Krise“. Wie ändert sich die
   Rangfolge, wenn eine Krise mit Wahrscheinlichkeit q wiederkommt?
C. Einfluss der Aufbereitung auf die Verteilung: Wochenersparnis Strom a1 (3 Uhr gegen 22 Uhr) mit unserer
   Aufbereitung gegen die verworfenen Alternativen (negative Preise auf 0 kappen, Ausreißer auf 1/99 % kappen,
   2022 mitkalibrieren).
Ausgabe: ergebnisse/merkmal.md, ergebnisse/merkmal_bootstrap.csv, ergebnisse/grafiken/06_merkmal_holdout.png,
         07_verteilung_zustand.png, 08_krise_2022.png, 35_aufbereitung_verteilung.png
"""
import importlib

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gemeinsam import TZ, params, pfad  # noqa: E402

de = importlib.import_module("06_regeln").de
n05 = importlib.import_module("05_matrix")
n02 = importlib.import_module("02_naechte")
BOOT_B, BOOT_BLOCK = 2000, 4
FARBE = {"a1": "#257de0", "a2": "#f47230", "a3": "#00b894"}
NAME = {"a1": "a1 feste Uhrzeit", "a2": "a2 Wochenplanung", "a3": "a3 Tagesplanung"}
JAHRESZEIT = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Frühling", 4: "Frühling", 5: "Frühling",
              6: "Sommer", 7: "Sommer", 8: "Sommer", 9: "Herbst", 10: "Herbst", 11: "Herbst"}
KANDIDATEN = ["kein Zustand", "Jahreszeit", "Preisniveau nachts", "Nachtspreizung (unser Merkmal)"]


def preisniveau_woche(p):
    """Ø Day-Ahead-Preis aller Nachtstunden 22–06 Uhr je Woche (Mo–So), €/MWh."""
    pr = pd.read_csv(pfad("data", "processed", "preise.csv"), parse_dates=["ts_utc"])
    lok = pr["ts_utc"].dt.tz_convert(TZ)
    h = lok.dt.hour
    r = p["reinigung"]
    nacht = pd.to_datetime(lok.dt.date) - pd.to_timedelta((h < r["fenster_ende_h"]).astype(int), unit="D")
    pr = pr.assign(nacht=nacht)[((h >= r["fenster_start_h"]) | (h < r["fenster_ende_h"])).values]
    pr["woche"] = pr["nacht"] - pd.to_timedelta(pr["nacht"].dt.weekday, unit="D")
    return pr.groupby("woche")["preis_eur_mwh"].mean().rename("preisniveau")


def gruppen(w):
    """Zustand je Woche für jeden Kandidaten; Grenzen nur aus dem Training."""
    tr = w["periode"] == "training"
    out = pd.DataFrame(index=w.index)
    out["kein Zustand"] = "alle"
    out["Jahreszeit"] = w["woche"].dt.month.map(JAHRESZEIT)
    for spalte, name in (("preisniveau", "Preisniveau nachts"), ("spreizung_eur_mwh", "Nachtspreizung (unser Merkmal)")):
        g1, g2 = np.quantile(w.loc[tr, spalte], [1 / 3, 2 / 3])
        out[name] = pd.cut(w[spalte], [-np.inf, g1, g2, np.inf], labels=["niedrig", "mittel", "hoch"]).astype(str)
    return out


def holdout(w, g, aktion):
    y = w[f"ers_{aktion}"]
    tr, te = w["periode"] == "training", w["periode"] == "test"
    sse0 = None
    zeilen = []
    for k in KANDIDATEN:
        mittel = y[tr].groupby(g.loc[tr, k]).mean()
        vorhersage = g.loc[te, k].map(mittel)
        fehler = y[te] - vorhersage
        sse = float((fehler ** 2).sum())
        sse0 = sse if k == "kein Zustand" else sse0
        # Anteil der Streuung, den die Gruppen im Test erklären (in-sample, nur zur Einordnung)
        r2_in = 1 - y[te].groupby(g.loc[te, k]).transform(lambda s: s - s.mean()).pow(2).sum() / \
            ((y[te] - y[te].mean()) ** 2).sum()
        zeilen.append({"aktion": aktion, "merkmal": k, "gruppen": g[k].nunique(),
                       "rmse_test": np.sqrt(sse / te.sum()), "r2_oos": 1 - sse / sse0, "r2_test_in": r2_in})
    return pd.DataFrame(zeilen)


def fehleranalyse(w, g, aktion="a1"):
    """Fehler des Merkmals im Test strukturiert: je Regime (systematisch?) und je Halbjahr (Streuung)."""
    k = "Nachtspreizung (unser Merkmal)"
    y = w[f"ers_{aktion}"]
    tr, te = w["periode"] == "training", w["periode"] == "test"
    mittel = y[tr].groupby(g.loc[tr, k]).mean()
    fehler = y[te] - g.loc[te, k].map(mittel)   # > 0: Test spart mehr als das Trainingsmittel der Zelle
    regime = g.loc[te, k]
    je_regime = pd.DataFrame({"n": fehler.groupby(regime).size(), "bias": fehler.groupby(regime).mean(),
                              "rmse": fehler.pow(2).groupby(regime).mean().pow(0.5),
                              "anteil_sse": fehler.pow(2).groupby(regime).sum() / fehler.pow(2).sum(),
                              "se": fehler.groupby(regime).std() / np.sqrt(fehler.groupby(regime).size())}
                             ).reindex(["niedrig", "mittel", "hoch"])
    halbjahr = w.loc[te, "woche"].dt.year.astype(str) + "-H" + np.where(w.loc[te, "woche"].dt.month <= 6, "1", "2")
    je_halbjahr = pd.DataFrame({"n": fehler.groupby(halbjahr).size(), "bias": fehler.groupby(halbjahr).mean(),
                                "rmse": fehler.pow(2).groupby(halbjahr).mean().pow(0.5)})
    return je_regime, je_halbjahr, float(fehler.mean())


def prognose(w, wo):
    """Holdout-R² eines Zustands, der vor der Woche bekannt ist: Spreizung der letzten vollständigen Vorwoche."""
    alle = wo.sort_values("woche").reset_index(drop=True)
    vor = alle.assign(vorwoche=alle["spreizung_eur_mwh"].shift(1),
                      abstand=alle["woche"].diff().dt.days)[["woche", "vorwoche", "abstand"]]
    v = w.merge(vor, on="woche", how="left")
    assert v["vorwoche"].notna().all() and (v["abstand"] <= 14).all()
    tr, te = v["periode"] == "training", v["periode"] == "test"
    g1, g2 = np.quantile(v.loc[tr, "vorwoche"], [1 / 3, 2 / 3])
    zust = pd.cut(v["vorwoche"], [-np.inf, g1, g2, np.inf], labels=["niedrig", "mittel", "hoch"]).astype(str)
    gleich = float((zust[te] == v.loc[te, "zustand"]).mean())
    zeilen = []
    for a in ("a1", "a2", "a3"):
        y = v[f"ers_{a}"]
        sse0 = float(((y[te] - y[tr].mean()) ** 2).sum())
        sse = float(((y[te] - zust[te].map(y[tr].groupby(zust[tr]).mean())) ** 2).sum())
        zeilen.append({"aktion": a, "rmse_test": np.sqrt(sse / te.sum()), "r2_oos": 1 - sse / sse0})
    return pd.DataFrame(zeilen).set_index("aktion"), gleich, int((v["abstand"] == 14).sum())


def guete_bootstrap(w, g, rng, aktion="a1", block=BOOT_BLOCK):
    """Block-Bootstrap über die Testwochen: Mittelwerte bleiben aus dem Training, gezogen werden Testwochen."""
    y = w[f"ers_{aktion}"]
    tr, te = w["periode"] == "training", w["periode"] == "test"
    fehler = {}
    for k in ("kein Zustand", "Jahreszeit", "Nachtspreizung (unser Merkmal)"):
        mittel = y[tr].groupby(g.loc[tr, k]).mean()
        fehler[k] = (y[te] - g.loc[te, k].map(mittel)).to_numpy()
    n = int(te.sum())
    starts = np.arange(n - block + 1)
    zeilen = []
    for _ in range(BOOT_B):
        idx = np.concatenate([np.arange(s0, s0 + block) for s0 in rng.choice(starts, int(np.ceil(n / block)))])[:n]
        sse = {k: float((f[idx] ** 2).sum()) for k, f in fehler.items()}
        r2s = 1 - sse["Nachtspreizung (unser Merkmal)"] / sse["kein Zustand"]
        r2j = 1 - sse["Jahreszeit"] / sse["kein Zustand"]
        zeilen.append({"rmse_spreizung": np.sqrt(sse["Nachtspreizung (unser Merkmal)"] / n),
                       "rmse_kein": np.sqrt(sse["kein Zustand"] / n), "r2_spreizung": r2s, "r2_jahreszeit": r2j,
                       "differenz": r2s - r2j})
    return pd.DataFrame(zeilen)


def aufbereitung_verteilung(p, wo):
    """Wochenersparnis Strom a1 (Start fest gegen 22 Uhr) unter unserer und den verworfenen Aufbereitungen."""
    pr = pd.read_csv(pfad("data", "processed", "preise.csv"), parse_dates=["ts_utc"])
    start = int(pd.read_csv(pfad("data", "processed", "aktionen_naechte.csv")).query("aktion == 'a1'")["start_h"].mode()[0])
    sq = p["reinigung"]["status_quo_start_h"]
    lo, hi = pr["preis_eur_mwh"].quantile([0.01, 0.99])
    varianten = {"unsere Aufbereitung": pr,
                 "negative Preise auf 0 gekappt": pr.assign(preis_eur_mwh=pr["preis_eur_mwh"].clip(lower=0)),
                 "Ausreißer auf 1/99 % gekappt": pr.assign(preis_eur_mwh=pr["preis_eur_mwh"].clip(lo, hi))}
    normal = wo[wo["periode"].isin(["training", "test"])]["woche"]
    mit_krise = wo[wo["periode"].isin(["training", "test", "stresstest"])]["woche"]
    out = {}
    for name, d in varianten.items():
        n = n02.naechte(d, p)
        n["nacht"] = pd.to_datetime(n["nacht"])
        k = n.pivot_table(index="nacht", columns="start_h", values="kosten_eur")
        e = (k[sq] - k[start]).rename("ers").to_frame()
        e["woche"] = e.index - pd.to_timedelta(e.index.weekday, unit="D")
        wsum = e.groupby("woche")["ers"].sum()
        out[name] = wsum[wsum.index.isin(normal)]
        if name == "unsere Aufbereitung":
            out["2022 mitkalibriert"] = wsum[wsum.index.isin(mit_krise)]
    return out, start


def krise(aw):
    """Erwartungswert je Aktion, wenn mit Wahrscheinlichkeit q eine Woche wie 2022 kommt (Zustand „Krise“)."""
    normal = aw[aw["periode"].isin(["training", "test"])]
    e, pj, _ = n05.matrix(normal, ["training", "test"])
    ew_normal = e.mul(pj, axis=1).sum(axis=1)
    k = aw[aw["periode"] == "stresstest"].groupby("aktion")["ersparnis_eur"].mean() * 52
    qs = np.round(np.arange(0, 0.51, 0.05), 2)
    tab = pd.DataFrame({q: (1 - q) * ew_normal + q * k for q in qs}).T
    return tab, k, ew_normal, (aw[aw["periode"] == "stresstest"]["woche"].nunique())


def _achsen(ax):
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 0) if v == int(v) else de(v, 1)))


def main():
    p = params()
    aw = pd.read_csv(pfad("data", "processed", "aktionen_wochen.csv"), parse_dates=["woche"])
    wo = pd.read_csv(pfad("data", "processed", "wochen.csv"), parse_dates=["woche"])
    ers = aw.pivot(index="woche", columns="aktion", values="ersparnis_eur").add_prefix("ers_")
    w = wo.merge(ers, left_on="woche", right_index=True).merge(preisniveau_woche(p), left_on="woche",
                                                              right_index=True)
    w = w[w["periode"].isin(["training", "test"])].reset_index(drop=True)
    g = gruppen(w)
    # Kontrolle: unsere Zustände müssen den Zuständen aus Schritt 3 entsprechen
    assert (g["Nachtspreizung (unser Merkmal)"] == w["zustand"]).all()
    h = pd.concat([holdout(w, g, a) for a in ("a1", "a2", "a3")], ignore_index=True)
    tab, k, ew_normal, n_krise = krise(aw)
    bs = guete_bootstrap(w, g, np.random.default_rng(p["seed"]))
    bs.to_csv(pfad("ergebnisse", "merkmal_bootstrap.csv"), index=False)
    p_h0 = (int((bs["differenz"] <= 0).sum()) + 1) / (len(bs) + 1)
    verteilung, start_a1 = aufbereitung_verteilung(p, wo)
    prog, prog_gleich, prog_luecke = prognose(w, wo)
    fa_regime, fa_halbjahr, fa_bias = fehleranalyse(w, g)
    # Sensitivität der Blocklänge (Hauptlauf oben mit BOOT_BLOCK); je Länge eigener Zufallsstrom mit demselben Seed
    bl_sens = {}
    for bl in (1, 2, 4, 8, 12):
        b2 = bs if bl == BOOT_BLOCK else guete_bootstrap(w, g, np.random.default_rng(p["seed"]), block=bl)
        bl_sens[bl] = (b2["r2_spreizung"].quantile(0.025), b2["r2_spreizung"].quantile(0.975),
                       b2["differenz"].quantile(0.025), int((b2["differenz"] > 0).sum()))

    # ---------- Bericht ----------
    with open(pfad("ergebnisse", "merkmal.md"), "w", encoding="utf-8") as f:
        f.write("# Merkmal (K3): Verbessert die Nachtspreizung das Ergebnis messbar?\n\n")
        f.write(f"Training {int((w['periode'] == 'training').sum())} Wochen (Grenzen und Mittelwerte), "
                f"Test {int((w['periode'] == 'test').sum())} Wochen (Prüfung). Zielgröße: Nettoersparnis je Woche "
                "ggü. a0.\n\n")
        for a in ("a1", "a2", "a3"):
            f.write(f"## {NAME[a]}\n\n| Merkmal | Gruppen | RMSE Test € je Woche | R²_oos (Holdout) | "
                    "R² im Test (nur Einordnung) |\n|---|---|---|---|---|\n")
            for _, r in h[h["aktion"] == a].iterrows():
                f.write(f"| {r['merkmal']} | {r['gruppen']} | {de(r['rmse_test'])} | {de(r['r2_oos'], 2)} | "
                        f"{de(r['r2_test_in'], 2)} |\n")
            f.write("\n")
        a1 = h[h["aktion"] == "a1"].set_index("merkmal")
        f.write(f"**Lesart:** Für a1 sinkt der Holdout-Fehler von {de(a1.loc['kein Zustand', 'rmse_test'])} € "
                f"(kein Zustand) auf {de(a1.loc['Nachtspreizung (unser Merkmal)', 'rmse_test'])} € je Woche "
                f"(R²_oos {de(a1.loc['Nachtspreizung (unser Merkmal)', 'r2_oos'], 2)}). Die Jahreszeit erreicht "
                f"nur R²_oos {de(a1.loc['Jahreszeit', 'r2_oos'], 2)}, das Preisniveau "
                f"{de(a1.loc['Preisniveau nachts', 'r2_oos'], 2)}. Für die Ersparnis zählt der Preisunterschied "
                "innerhalb der Nacht und nicht, wie teuer Strom insgesamt ist. Genau das misst unser Merkmal. "
                "Mit ihm sind die Zellen der Ergebnismatrix in sich einheitlicher, und jede Zelle sagt mehr aus.\n\n")
        q = bs.quantile([0.025, 0.975])
        f.write(f"**Unsicherheit und H₀ (Block-Bootstrap über die {int((w['periode'] == 'test').sum())} Testwochen, "
                f"Blocklänge {BOOT_BLOCK}, {de(BOOT_B)} Stichproben, Seed {p['seed']}):** RMSE mit Nachtspreizung "
                f"{de(q.loc[0.025, 'rmse_spreizung'])} bis {de(q.loc[0.975, 'rmse_spreizung'])} € je Woche, ohne Zustand "
                f"{de(q.loc[0.025, 'rmse_kein'])} bis {de(q.loc[0.975, 'rmse_kein'])} €. R²_oos Nachtspreizung "
                f"{de(q.loc[0.025, 'r2_spreizung'], 2)} bis {de(q.loc[0.975, 'r2_spreizung'], 2)}, Jahreszeit "
                f"{de(q.loc[0.025, 'r2_jahreszeit'], 2)} bis {de(q.loc[0.975, 'r2_jahreszeit'], 2)} (je 95 %). "
                f"H₀ „Die Nachtspreizung erklärt die Ersparnis nicht besser als die Jahreszeit“: Der Vorsprung im R² "
                f"liegt bei {de(q.loc[0.025, 'differenz'], 2)} bis {de(q.loc[0.975, 'differenz'], 2)} und ist in "
                f"{de(int((bs['differenz'] > 0).sum()))} von {de(len(bs))} Stichproben positiv; einseitiger p-Wert "
                + (f"< {de(1 / (len(bs) + 1) * 2, 3)}" if p_h0 * (len(bs) + 1) <= 1 else f"= {de(p_h0, 3)}")
                + ", **H₀ verworfen**.\n\n" if p_h0 < 0.05 else ", H₀ nicht verworfen.\n\n")
        f.write("**Blocklänge geprüft:** Die Blocklänge legt fest, wie viel Zusammenhang benachbarter Wochen erhalten "
                "bleibt. " + ("Das Ergebnis hängt nicht an der Wahl der Blocklänge:" if min(v[2] for v in bl_sens.values()) > 0
                               else "**Bei mindestens einer Blocklänge schließt der Vorsprung die 0 ein:**")
                + "\n\n| Blocklänge (Wochen) | R²_oos "
                "Nachtspreizung 95 % | Vorsprung vor Jahreszeit, unteres 2,5-%-Quantil | Stichproben mit Vorsprung |\n"
                "|---|---|---|---|\n")
        for bl, (lo, hi, dlo, npos) in bl_sens.items():
            f.write(f"| {bl}{' (Hauptlauf)' if bl == BOOT_BLOCK else ''} | {de(lo, 2)} bis {de(hi, 2)} | "
                    f"{de(dlo, 2)} | {de(npos)} von {de(BOOT_B)} |\n")
        f.write("\n")
        f.write("**Warum RMSE in € je Woche als Gütemaß?** Er ist in Geld lesbar und bestraft große Fehlgriffe "
                "stärker als der mittlere absolute Fehler (MAE); R²_oos ist derselbe Vergleich relativ zum Modell ohne "
                "Zustand (R²_oos = 1 − (RMSE_Merkmal / RMSE_ohne)²) und steht darum daneben.\n\n")
        f.write("Hinweis zum Zirkelschluss-Einwand: Die Spreizung hängt am selben Preis wie die Ersparnis. Das ist "
                "gewollt: Ein Umweltzustand soll die Ergebnisse trennen. Er ist keine Prognose. Dass niemand das "
                "Regime im Voraus kennen muss, zeigt der EVPI von wenigen hundert € pro Jahr (Schritt 6). "
                "Die Grenzen stammen nur aus dem Training, der Test liegt in einem anderen Zeitraum.\n\n")
        f.write("## Prognostische Gegenprobe (Zustand aus der Vorwoche)\n\n"
                "Der Zustand wird hier aus der Spreizung der letzten vollständigen Vorwoche gebildet, ist also vor "
                "der Woche bekannt. Terzilgrenzen nur aus dem Training, Messung wie oben im Test"
                + (f" (in {prog_luecke} Wochen nach einer Lücke im Datensatz gilt die Woche davor)" if prog_luecke else "")
                + ".\n\n| Aktion | RMSE Test € je Woche | R²_oos (Holdout) |\n|---|---|---|\n")
        for a in ("a1", "a2", "a3"):
            f.write(f"| {NAME[a]} | {de(prog.loc[a, 'rmse_test'])} | {de(prog.loc[a, 'r2_oos'], 2)} |\n")
        f.write(f"\n**Lesart:** Vorab bekannt erklärt die Spreizung im Test R²_oos "
                f"{de(prog.loc['a1', 'r2_oos'], 2)} der Ersparnis von a1, gegenüber "
                f"{de(a1.loc['Nachtspreizung (unser Merkmal)', 'r2_oos'], 2)} mit der Spreizung derselben Woche. "
                f"Das Regime der Vorwoche trifft das Regime der Woche in {de(prog_gleich * 100)} % der Testwochen. "
                "Der Unterschied zeigt, wie viel des R² aus der Nähe zur Zielgröße kommt. Für die Entscheidung "
                "zählt das wenig: a1 ist eine feste Uhrzeit und braucht keine Prognose, und perfekte Kenntnis des "
                "Regimes wäre nur den EVPI wert (Schritt 6).\n\n")
        f.write("## Fehleranalyse: Wo liegt das Merkmal daneben? (a1, Testwochen)\n\n"
                "Fehler = tatsächliche Ersparnis der Testwoche minus Trainingsmittel ihres Regimes; positiv heißt, "
                "die Woche spart mehr als vorhergesagt.\n\n"
                "| Regime | Testwochen | mittlerer Fehler € je Woche | RMSE € je Woche | Anteil am Fehlerquadrat |\n"
                "|---|---|---|---|---|\n")
        for r_name, r in fa_regime.iterrows():
            f.write(f"| {r_name} | {int(r['n'])} | {de(r['bias']).replace("-", "−")} | {de(r['rmse'])} | {de(r['anteil_sse'] * 100)} % |\n")
        f.write("\n| Halbjahr | Testwochen | mittlerer Fehler € je Woche | RMSE € je Woche |\n|---|---|---|---|\n")
        for hj, r in fa_halbjahr.iterrows():
            f.write(f"| {hj} | {int(r['n'])} | {de(r['bias']).replace("-", "−")} | {de(r['rmse'])} |\n")
        groesst = fa_regime["anteil_sse"].idxmax()
        hj_max = fa_halbjahr["rmse"].idxmax()
        f.write(f"\n**Lesart:** {de(fa_regime.loc[groesst, 'anteil_sse'] * 100)} % des Fehlerquadrats entstehen im "
                f"Regime {groesst}. Dort liegt das Merkmal im Mittel "
                + ("zu niedrig" if fa_regime.loc[groesst, "bias"] > 0 else "zu hoch")
                + f" (mittlerer Fehler {de(fa_regime.loc[groesst, 'bias'])} € je Woche, das sind "
                f"{de(abs(fa_regime.loc[groesst, 'bias']) / fa_regime.loc[groesst, 'se'], 1)} Standardfehler, "
                + ("also gesichert" if abs(fa_regime.loc[groesst, "bias"]) > 2 * fa_regime.loc[groesst, "se"]
                   else "also bei dieser Streuung nicht gesichert")
                + "). Das oberste Drittel ist nach oben offen; einzelne extreme Wochen sparen weit mehr als das "
                "Trainingsmittel. In den Regimen "
                + " und ".join(x for x in ("niedrig", "mittel", "hoch") if x != groesst)
                + f" bleibt der Fehler bei höchstens {de(fa_regime.drop(groesst)['rmse'].max())} € je Woche. "
                f"Über die Zeit ist die Streuung im Halbjahr {hj_max} am größten "
                f"(RMSE {de(fa_halbjahr.loc[hj_max, 'rmse'])} €). Über alle Testwochen liegt der mittlere Fehler bei "
                f"{de(fa_bias)} € je Woche. Für die Entscheidung heißt das: Der Fehler sitzt in den teuren Wochen, und "
                + ("dort unterschätzt die Matrix die Ersparnis eher, als dass sie sie überschätzt.\n\n"
                   if fa_regime.loc[groesst, "bias"] > 0 else "dort überschätzt die Matrix die Ersparnis eher.\n\n"))
        f.write(f"## Ausreißer 2022 als Zustand „Krise“ ({n_krise} vollständige Wochen)\n\n")
        f.write("| Aktion | normal (Bayes) T€/a | Krise 2022 T€/a | Faktor |\n|---|---|---|---|\n")
        for a in ("a1", "a2", "a3"):
            f.write(f"| {NAME[a]} | {de(ew_normal[a] / 1000, 1)} | {de(k[a] / 1000, 1)} | "
                    f"{de(k[a] / ew_normal[a], 1)} |\n")
        beste = tab[["a1", "a2", "a3"]].idxmax(axis=1)
        f.write(f"\nRangfolge bei Krisenwahrscheinlichkeit q = 0 bis 0,5: beste Aktion "
                + ", ".join(f"q = {de(q, 2)}: {b}" for q, b in beste.items() if q in (0.0, 0.1, 0.25, 0.5))
                + ". " + ("a3 liegt bei jedem q hinten" if (tab["a3"] < tab[["a1", "a2"]].max(axis=1)).all()
                         else "**a3 liegt nicht bei jedem q hinten**")
                + f". a3 gewinnt in der Krise relativ am meisten (Faktor {de(k['a3'] / ew_normal['a3'], 1)}), "
                "weil starke Preissprünge innerhalb der Nacht die tägliche Wahl belohnen. Den Abstand holt a3 "
                "trotzdem nicht auf.\n\n")
        f.write("**Lesart:** Die Krise kippt die Wahl nicht, sie verstärkt sie. In einem Jahr wie 2022 spart das "
                f"Verlegen rund das {de(k['a1'] / ew_normal['a1'], 1)}-Fache. Die Maßnahme wirkt also wie eine "
                "Versicherung, die gerade in teuren Phasen am meisten bringt. 2022 dient nur als Szenario, "
                "Grenzen und Wahrscheinlichkeiten bestimmt es nicht.\n\n")
        f.write(f"## C. Einfluss der Aufbereitung auf die Verteilung (Wochenersparnis Strom a1, Start {start_a1} Uhr "
                "gegen 22 Uhr)\n\n| Aufbereitung | Wochen | Mittel € | 5 % | 25 % | Median | 75 % | 95 % |\n"
                "|---|---|---|---|---|---|---|---|\n")
        for name, v in verteilung.items():
            qq = v.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
            f.write(f"| {name} | {len(v)} | {de(v.mean())} | " + " | ".join(de(x) for x in qq) + " |\n")
        basis = verteilung["unsere Aufbereitung"]
        f.write(f"\n**Lesart:** Negative Preise auf 0 zu kappen ändert das Mittel um "
                f"{de(round(verteilung['negative Preise auf 0 gekappt'].mean() - basis.mean()) + 0.0)} € je Woche, das Kappen von "
                f"Ausreißern um {de(round(verteilung['Ausreißer auf 1/99 % gekappt'].mean() - basis.mean()) + 0.0)} €. Würde 2022 "
                f"mitkalibriert, stiege das Mittel um {de(verteilung['2022 mitkalibriert'].mean() - basis.mean())} € und "
                f"das 95-%-Quantil von {de(basis.quantile(0.95))} auf {de(verteilung['2022 mitkalibriert'].quantile(0.95))} €: "
                "Die Krise würde die normale Lage überzeichnen. Darum bleibt 2022 ein eigenes Szenario.\n")

    # ---------- Grafik 35: Verteilung je Aufbereitung ----------
    fig, ax = plt.subplots(figsize=(9, 4.2))
    namen = list(verteilung)
    ax.boxplot([verteilung[n_].to_numpy() for n_ in namen], orientation="horizontal", widths=0.5, showfliers=False,
               medianprops={"color": "#191919"}, boxprops={"color": "#2251ff"}, whiskerprops={"color": "#2251ff"},
               capprops={"color": "#2251ff"}, whis=(5, 95))
    for i, n_ in enumerate(namen, start=1):
        ax.plot(verteilung[n_].mean(), i, "D", color="#051c2c", ms=6)
    ax.set_yticks(range(1, len(namen) + 1), namen, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlabel("Stromersparnis a1 gegenüber 22 Uhr, € je Woche (Box = mittlere 50 %, Strich = 5–95 %, Raute = Mittel)",
                  fontsize=9)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v)))
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.set_title("Kappen ändert die Verteilung kaum, 2022 mitzurechnen würde sie stark verschieben", fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "35_aufbereitung_verteilung.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 06: Holdout-Fehler je Merkmal ----------
    fig, ax = plt.subplots(figsize=(8.5, 4))
    x = np.arange(len(KANDIDATEN) - 1)
    breite = 0.26
    for i, a in enumerate(("a1", "a2", "a3")):
        v = h[(h["aktion"] == a) & (h["merkmal"] != "kein Zustand")]["r2_oos"].to_numpy()
        balken = ax.bar(x + (i - 1) * (breite + 0.02), v, breite, color=FARBE[a], label=NAME[a])
        for b, wert in zip(balken, v):
            ax.text(b.get_x() + b.get_width() / 2, max(wert, 0) + 0.015, de(wert, 2), ha="center", fontsize=8,
                    color="#191919")
    ax.axhline(0, color="#666666", lw=1)
    ax.set_xticks(x, [k.replace(" (unser Merkmal)", "\n(unser Merkmal)") for k in KANDIDATEN[1:]], fontsize=9)
    ax.set_ylabel("R² außerhalb der Stichprobe\n(Test 2025–10/2026)", fontsize=9)
    _achsen(ax)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_title("Unser Merkmal Nachtspreizung erklärt die Ersparnis im Test weit besser als Jahreszeit oder Preisniveau",
                 fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "06_merkmal_holdout.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 07: Verteilung der Wochenersparnis a1 nach Zustand (Test) ----------
    te = w["periode"] == "test"
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, k_, ordnung in ((axes[0], "Jahreszeit", ["Winter", "Frühling", "Sommer", "Herbst"]),
                            (axes[1], "Nachtspreizung (unser Merkmal)", ["niedrig", "mittel", "hoch"])):
        daten = [w.loc[te & (g[k_] == s), "ers_a1"].to_numpy() for s in ordnung]
        ax.boxplot(daten, widths=0.5, showfliers=False, medianprops={"color": "#191919"},
                   boxprops={"color": "#257de0"}, whiskerprops={"color": "#257de0"}, capprops={"color": "#257de0"})
        rng = np.random.default_rng(p["seed"])
        for i, d in enumerate(daten, start=1):
            ax.plot(i + rng.uniform(-0.12, 0.12, len(d)), d, "o", ms=3.5, color="#257de0", alpha=0.45)
        ax.set_xticks(range(1, len(ordnung) + 1), [f"{s}\n(n = {len(d)})" for s, d in zip(ordnung, daten)], fontsize=9)
        r2 = h[(h["aktion"] == "a1") & (h["merkmal"] == k_)]["r2_oos"].iloc[0]
        ax.set_title(f"{k_.replace(' (unser Merkmal)', '')}: R²_oos = {de(r2, 2)}", fontsize=10, loc="left")
        _achsen(ax)
    axes[0].set_ylabel("Ersparnis a1 ggü. 22 Uhr, € je Woche")
    fig.suptitle("Nach Spreizung getrennt, liegen die Testwochen in klar getrennten Gruppen, nach Jahreszeit nicht",
                 fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "07_verteilung_zustand.png"), dpi=150)
    plt.close(fig)

    # ---------- Grafik 08: Krise als Zustand ----------
    fig, ax = plt.subplots(figsize=(8, 4))
    for a in ("a1", "a2", "a3"):
        ax.plot(tab.index, tab[a] / 1000, color=FARBE[a], lw=2)
    ende = tab.iloc[-1] / 1000
    if abs(ende["a1"] - ende["a2"]) < 4:          # Linien liegen aufeinander: ein gemeinsames Etikett
        ax.text(tab.index[-1] + 0.01, (ende["a1"] + ende["a2"]) / 2, "a1 feste Uhrzeit und\na2 Wochenplanung\n(gleichauf)",
                color="#191919", fontsize=9, va="center")
    else:
        for a in ("a1", "a2"):
            ax.text(tab.index[-1] + 0.01, ende[a], NAME[a], color="#191919", fontsize=9, va="center")
    ax.text(tab.index[-1] + 0.01, ende["a3"], NAME["a3"], color="#191919", fontsize=9, va="center")
    ax.set_xlim(0, 0.68)
    ax.set_xlabel("Wahrscheinlichkeit, dass eine Woche wie 2022 ist (q)")
    ax.set_ylabel("Erwartete Ersparnis ggü. 22 Uhr, T€ pro Jahr")
    _achsen(ax)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: de(v, 1)))
    ax.set_title("Eine Krise wie 2022 kippt die Wahl nicht: Verlegen bringt dann noch mehr", fontsize=10.5, loc="left")
    fig.tight_layout()
    fig.savefig(pfad("ergebnisse", "grafiken", "08_krise_2022.png"), dpi=150)
    plt.close(fig)
    h.to_csv(pfad("ergebnisse", "merkmal_holdout.csv"), index=False)
    print(open(pfad("ergebnisse", "merkmal.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
