# Schnittstellen zwischen den Schritten (K5)

Automatisch erzeugt aus `src/schnittstellen.py`. Jede Datei wird in `tests/test_daten.py` gegen dieses Schema geprüft (Spalten, Schlüssel eindeutig, keine Lücken, Wertebereiche).

## `data/processed/preise.csv`

Schreibt: `01_daten.py` · liest: 02_naechte.py, 07, 08 · Schlüssel: ts_utc

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `ts_utc` | Zeitstempel UTC | – | Beginn der Lieferstunde |
| `ts_lokal` | Zeitstempel Europe/Berlin | – | dieselbe Stunde in lokaler Zeit |
| `datum` | Datum | – | lokales Kalenderdatum |
| `stunde` | ganze Zahl 0–23 | h | lokale Stunde |
| `preis_eur_mwh` | Dezimalzahl, 2 Nachkommastellen | €/MWh | Day-Ahead-Preis DE-LU |

## `data/processed/naechte.csv`

Schreibt: `02_naechte.py` · liest: 04, 07, 09, 10 · Schlüssel: nacht, start_h

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `nacht` | Datum | – | Abend des Datums 22 Uhr bis 06 Uhr Folgetag |
| `start_h` | ganze Zahl aus 22, 23, 0–4 | h | lokale Startstunde des 2-h-Blocks |
| `start_utc` | Zeitstempel UTC | – | Start des Blocks |
| `kosten_eur` | Dezimalzahl | € | Leistung × Σ Preise × Spot-Anteil |
| `preis_mittel` | Dezimalzahl | €/MWh | mittlerer Preis im Block |
| `stunden_nacht` | ganze Zahl 7–9 | h | Stunden der Nacht (Zeitumstellung 7 bzw. 9) |

## `data/processed/nacht_merkmale.csv`

Schreibt: `02_naechte.py` · liest: 03_zustaende.py, 08 · Schlüssel: nacht

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `nacht` | Datum | – | wie naechte.csv |
| `kosten_status_quo` | Dezimalzahl | € | Stromkosten 22–24 Uhr |
| `kosten_min` | Dezimalzahl | € | Stromkosten des günstigsten Blocks |
| `bester_start_h` | ganze Zahl | h | Start des günstigsten Blocks |
| `spreizung_eur_mwh` | Dezimalzahl ≥ 0 | €/MWh | (Status quo − Minimum) / (Leistung × Dauer) |

## `data/processed/wochen.csv`

Schreibt: `03_zustaende.py` · liest: 04, 08, 09 · Schlüssel: woche

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `woche` | Datum (Montag) | – | Woche Mo–So nach Nachtdatum |
| `naechte` | ganze Zahl = 7 | – | nur volle Wochen |
| `spreizung_eur_mwh` | Dezimalzahl | €/MWh | Ø Nachtspreizung der Woche |
| `periode` | Text: training, test, stresstest | – | Zeitraum laut params.yaml |
| `zustand` | Text: niedrig, mittel, hoch | – | Preisregime nach Trainingsterzilen |

## `data/processed/aktionen_naechte.csv`

Schreibt: `04_aktionen.py` · liest: 10_pruefung.py · Schlüssel: nacht, aktion

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `nacht` | Datum | – | wie naechte.csv |
| `aktion` | Text: a0–a3 | – | Aktion |
| `start_h` | ganze Zahl | h | gewählte Startstunde |
| `strom_eur` | Dezimalzahl | € | Stromkosten des Blocks |
| `personal_eur` | Dezimalzahl | € | Personalkosten inkl. höchstem Zuschlag |
| `bereitschaft_eur` | Dezimalzahl | € | Rufbereitschaft (nur a3) |
| `gesamt_eur` | Dezimalzahl | € | Summe der drei Kosten |
| `woche` | Datum (Montag) | – | Woche der Nacht |

## `data/processed/aktionen_wochen.csv`

Schreibt: `04_aktionen.py` · liest: 05, 06, 08, 09, 10 · Schlüssel: woche, aktion

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `woche` | Datum (Montag) | – | nur Wochen, in denen alle vier Aktionen vollständig sind |
| `aktion` | Text: a0–a3 | – | Aktion |
| `strom_eur` | Dezimalzahl | € | Summe der Woche |
| `personal_eur` | Dezimalzahl | € | Summe der Woche |
| `bereitschaft_eur` | Dezimalzahl | € | Summe der Woche |
| `gesamt_eur` | Dezimalzahl | € | Summe der Woche |
| `naechte` | ganze Zahl = 7 | – | Nächte der Woche |
| `periode` | Text | – | wie wochen.csv |
| `zustand` | Text | – | wie wochen.csv |
| `ersparnis_eur` | Dezimalzahl | € je Woche | gesamt(a0) − gesamt(Aktion) |

## `ergebnisse/matrix.csv`

Schreibt: `05_matrix.py` · liest: 06_regeln.py · Schlüssel: aktion

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `aktion` | Text: a0–a3 | – | Zeile der Ergebnismatrix |
| `niedrig` | Dezimalzahl | € pro Jahr | Ø Wochenersparnis im Zustand × 52 |
| `mittel` | Dezimalzahl | € pro Jahr | wie oben |
| `hoch` | Dezimalzahl | € pro Jahr | wie oben |

## `ergebnisse/wahrscheinlichkeiten.csv`

Schreibt: `05_matrix.py` · liest: 06_regeln.py · Schlüssel: zustand

| Spalte | Typ | Einheit | Bedeutung |
|---|---|---|---|
| `zustand` | Text | – | niedrig, mittel, hoch |
| `p` | Dezimalzahl 0–1, Summe 1 | – | relative Häufigkeit Training + Test |
| `wochen` | ganze Zahl | – | Anzahl Wochen |

