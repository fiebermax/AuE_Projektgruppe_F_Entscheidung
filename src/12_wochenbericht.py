"""Schritt 12 (K7): Automatischer Wochenbericht für den Energieeinkauf (jeden Montag, nach 00_abruf und make all).

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Inhalt: Ersparnis der letzten vollständigen Woche, gleitendes Mittel, Ampel (ok / Warnung / Rücknahme prüfen),
beste Stunde der letzten 52 Wochen, Summe der letzten 52 Wochen. Ein Blick genügt; Entscheidungen trifft der Mensch.
Betrieb: per Zeitplan (cron oder Workflow-Werkzeug) `cd src && python3 00_abruf.py && cd .. && make all`.
Ausgabe: ergebnisse/wochenbericht.md
"""
import importlib

import pandas as pd

from gemeinsam import de, params, pfad

st11 = importlib.import_module("11_steuerung")


def bericht(d, warn, st, beste):
    fenster = st["fenster_wochen"]
    gl = d["ersparnis"].rolling(fenster).mean()
    woche = d.index[-1]
    wert, mittel = d["ersparnis"].iloc[-1], gl.iloc[-1]
    if mittel < st["ruecknahme_eur_woche"]:
        ampel = "ROT – Rücknahme prüfen (Werkleitung)"
    elif mittel < warn:
        ampel = "GELB – Ursache prüfen (Energieeinkauf)"
    else:
        ampel = "GRÜN – keine Aktion"
    letzte52 = d["ersparnis"].iloc[-52:].sum()
    return (f"# Wochenbericht Reinigung 3 Uhr – Woche ab {woche.date()}\n\n"
            f"| Kennzahl | Wert |\n|---|---|\n"
            f"| Ersparnis dieser Woche ggü. 22 Uhr | {de(wert)} € |\n"
            f"| gleitendes Mittel {fenster} Wochen | {de(mittel)} € |\n"
            f"| Ampel | **{ampel}** |\n"
            f"| Schwellen | Warnung < {de(warn)} €, Rücknahme < {de(st['ruecknahme_eur_woche'])} € (gleitend) |\n"
            f"| beste Startstunde der letzten 52 Wochen | {beste['beste']} Uhr (Vorteil ggü. aktuell "
            f"{de(beste['vorteil_eur_jahr'])} € pro Jahr; Wechsel erst ab {de(st['wechsel_schwelle_eur_jahr'])} €) |\n"
            f"| Summe der letzten 52 Wochen | {de(letzte52)} € |\n\n"
            "Quelle: Day-Ahead-Preise Bundesnetzagentur | SMARD.de (CC BY 4.0); Rechnung: `make all`.\n")


def main():
    p = params()
    st = p["steuerung"]
    d = st11.wochenkennzahl()
    d["ersparnis"] = d["strom"] + d["personal"]
    warn = st11.warnschwelle(d, st)
    beste = st11.nachsteuern(p, st["wechsel_schwelle_eur_jahr"]).iloc[-1]
    text = bericht(d, warn, st, beste)
    with open(pfad("ergebnisse", "wochenbericht.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
