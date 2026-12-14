"""Schnittstellen zwischen den Schritten: eine Quelle für Dokumentation (docs/schnittstellen.md) und Tests.

Paketverantwortung (Prüfung und Entscheidung): R2 Max Fieber. Erarbeitet in den gemeinsamen Teamsitzungen, siehe docs/projekttagebuch.md.

Jede Datei: wer schreibt sie, wer liest sie, Schlüssel, und je Spalte Typ, Einheit und Bedeutung.
`python3 schnittstellen.py` schreibt die Dokumentation neu; tests/test_daten.py prüft jede Datei gegen dieses Schema.
"""
from gemeinsam import pfad

SCHEMA = {
    "data/processed/preise.csv": {
        "schreibt": "01_daten.py", "liest": "02_naechte.py, 07, 08", "schluessel": ["ts_utc"],
        "spalten": {
            "ts_utc": ("Zeitstempel UTC", "–", "Beginn der Lieferstunde"),
            "ts_lokal": ("Zeitstempel Europe/Berlin", "–", "dieselbe Stunde in lokaler Zeit"),
            "datum": ("Datum", "–", "lokales Kalenderdatum"),
            "stunde": ("ganze Zahl 0–23", "h", "lokale Stunde"),
            "preis_eur_mwh": ("Dezimalzahl, 2 Nachkommastellen", "€/MWh", "Day-Ahead-Preis DE-LU"),
        }},
    "data/processed/naechte.csv": {
        "schreibt": "02_naechte.py", "liest": "04, 07, 09, 10", "schluessel": ["nacht", "start_h"],
        "spalten": {
            "nacht": ("Datum", "–", "Abend des Datums 22 Uhr bis 06 Uhr Folgetag"),
            "start_h": ("ganze Zahl aus 22, 23, 0–4", "h", "lokale Startstunde des 2-h-Blocks"),
            "start_utc": ("Zeitstempel UTC", "–", "Start des Blocks"),
            "kosten_eur": ("Dezimalzahl", "€", "Leistung × Σ Preise × Spot-Anteil"),
            "preis_mittel": ("Dezimalzahl", "€/MWh", "mittlerer Preis im Block"),
            "stunden_nacht": ("ganze Zahl 7–9", "h", "Stunden der Nacht (Zeitumstellung 7 bzw. 9)"),
        }},
    "data/processed/nacht_merkmale.csv": {
        "schreibt": "02_naechte.py", "liest": "03_zustaende.py, 08", "schluessel": ["nacht"],
        "spalten": {
            "nacht": ("Datum", "–", "wie naechte.csv"),
            "kosten_status_quo": ("Dezimalzahl", "€", "Stromkosten 22–24 Uhr"),
            "kosten_min": ("Dezimalzahl", "€", "Stromkosten des günstigsten Blocks"),
            "bester_start_h": ("ganze Zahl", "h", "Start des günstigsten Blocks"),
            "spreizung_eur_mwh": ("Dezimalzahl ≥ 0", "€/MWh", "(Status quo − Minimum) / (Leistung × Dauer)"),
        }},
    "data/processed/wochen.csv": {
        "schreibt": "03_zustaende.py", "liest": "04, 08, 09", "schluessel": ["woche"],
        "spalten": {
            "woche": ("Datum (Montag)", "–", "Woche Mo–So nach Nachtdatum"),
            "naechte": ("ganze Zahl = 7", "–", "nur volle Wochen"),
            "spreizung_eur_mwh": ("Dezimalzahl", "€/MWh", "Ø Nachtspreizung der Woche"),
            "periode": ("Text: training, test, stresstest", "–", "Zeitraum laut params.yaml"),
            "zustand": ("Text: niedrig, mittel, hoch", "–", "Preisregime nach Trainingsterzilen"),
        }},
    "data/processed/aktionen_naechte.csv": {
        "schreibt": "04_aktionen.py", "liest": "10_pruefung.py", "schluessel": ["nacht", "aktion"],
        "spalten": {
            "nacht": ("Datum", "–", "wie naechte.csv"),
            "aktion": ("Text: a0–a3", "–", "Aktion"),
            "start_h": ("ganze Zahl", "h", "gewählte Startstunde"),
            "strom_eur": ("Dezimalzahl", "€", "Stromkosten des Blocks"),
            "personal_eur": ("Dezimalzahl", "€", "Personalkosten inkl. höchstem Zuschlag"),
            "bereitschaft_eur": ("Dezimalzahl", "€", "Rufbereitschaft (nur a3)"),
            "gesamt_eur": ("Dezimalzahl", "€", "Summe der drei Kosten"),
            "woche": ("Datum (Montag)", "–", "Woche der Nacht"),
        }},
    "data/processed/aktionen_wochen.csv": {
        "schreibt": "04_aktionen.py", "liest": "05, 06, 08, 09, 10", "schluessel": ["woche", "aktion"],
        "spalten": {
            "woche": ("Datum (Montag)", "–", "nur Wochen, in denen alle vier Aktionen vollständig sind"),
            "aktion": ("Text: a0–a3", "–", "Aktion"),
            "strom_eur": ("Dezimalzahl", "€", "Summe der Woche"),
            "personal_eur": ("Dezimalzahl", "€", "Summe der Woche"),
            "bereitschaft_eur": ("Dezimalzahl", "€", "Summe der Woche"),
            "gesamt_eur": ("Dezimalzahl", "€", "Summe der Woche"),
            "naechte": ("ganze Zahl = 7", "–", "Nächte der Woche"),
            "periode": ("Text", "–", "wie wochen.csv"),
            "zustand": ("Text", "–", "wie wochen.csv"),
            "ersparnis_eur": ("Dezimalzahl", "€ je Woche", "gesamt(a0) − gesamt(Aktion)"),
        }},
    "ergebnisse/matrix.csv": {
        "schreibt": "05_matrix.py", "liest": "06_regeln.py", "schluessel": ["aktion"],
        "spalten": {
            "aktion": ("Text: a0–a3", "–", "Zeile der Ergebnismatrix"),
            "niedrig": ("Dezimalzahl", "€ pro Jahr", "Ø Wochenersparnis im Zustand × 52"),
            "mittel": ("Dezimalzahl", "€ pro Jahr", "wie oben"),
            "hoch": ("Dezimalzahl", "€ pro Jahr", "wie oben"),
        }},
    "ergebnisse/wahrscheinlichkeiten.csv": {
        "schreibt": "05_matrix.py", "liest": "06_regeln.py", "schluessel": ["zustand"],
        "spalten": {
            "zustand": ("Text", "–", "niedrig, mittel, hoch"),
            "p": ("Dezimalzahl 0–1, Summe 1", "–", "relative Häufigkeit Training + Test"),
            "wochen": ("ganze Zahl", "–", "Anzahl Wochen"),
        }},
}


def doku():
    with open(pfad("docs", "schnittstellen.md"), "w", encoding="utf-8") as f:
        f.write("# Schnittstellen zwischen den Schritten (K5)\n\n"
                "Automatisch erzeugt aus `src/schnittstellen.py`. Jede Datei wird in `tests/test_daten.py` gegen "
                "dieses Schema geprüft (Spalten, Schlüssel eindeutig, keine Lücken, Wertebereiche).\n\n")
        for datei, s in SCHEMA.items():
            f.write(f"## `{datei}`\n\nSchreibt: `{s['schreibt']}` · liest: {s['liest']} · Schlüssel: "
                    f"{', '.join(s['schluessel'])}\n\n| Spalte | Typ | Einheit | Bedeutung |\n|---|---|---|---|\n")
            for sp, (typ, einheit, text) in s["spalten"].items():
                f.write(f"| `{sp}` | {typ} | {einheit} | {text} |\n")
            f.write("\n")


if __name__ == "__main__":
    doku()
    print("schnittstellen: docs/schnittstellen.md geschrieben")
