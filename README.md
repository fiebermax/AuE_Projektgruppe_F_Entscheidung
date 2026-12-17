# Reinigung in die billige Nacht – welche Strategie ab 2027?

Entscheidungsprojekt der **Projektgruppe F** im Kurs *Analyse und Entscheidung* (Hochschule München, WS 26/27).
Leitfrage: Welche Reinigungsstrategie soll ein bayerisches Molkereiwerk ab 2027 einführen, damit die erwartete
Nettoersparnis möglichst hoch ist, die Hygienefreigabe gesichert bleibt und die Personalbelastung vertretbar ist?

## Schnellstart (Benutzerdokumentation)

Voraussetzung: Python 3.13, `make`. Laufzeit `make all` ca. 6 Minuten (Schritt 7 rechnet rund 300 Szenarien).

```bash
pip install -r requirements.txt   # alle Versionen fest
make all    # rechnet alles von den Rohdaten bis zu Tabellen und Grafiken neu
make test   # prüft Datenannahmen, Schnittstellen und Rechenregeln (pytest)
```

Alle Annahmen stehen in `params.yaml` (mit Quelle oder Spanne). Ein fester Seed (42) macht jeden Lauf gleich.

## Mit neuen Daten rechnen

```bash
cd src && python3 00_abruf.py          # holt neue SMARD-Wochen, prüft und trägt SHA-256 ins Manifest ein
```

1. Das Skript nennt den letzten vollständigen Tag. Diesen Tag in `params.yaml` unter `zeitraeume.daten_bis` eintragen,
   bei Bedarf auch das Ende von `zeitraeume.test`.
2. `make all` und `make test` ausführen. Bricht ein Lauf ab, steht die verletzte Prüfregel in der Meldung
   (z. B. fehlende Stunde, Preis außerhalb der Börsengrenzen, geänderte Rohdatei).
3. Jeden Montag: `ergebnisse/wochenbericht.md` lesen (Ampel grün/gelb/rot, Schwellen in `params.yaml` → `steuerung`).
4. Vorhandene Rohdateien werden nie überschrieben; nachträglich ergänzte Wochen bekommen einen eigenen Dateinamen,
   die alte Zeile im Manifest wird auf „ersetzt“ gesetzt.

Ohne Netz: Wochendateien von https://www.smard.de (Großhandelspreise, DE-LU, Stunde) nach `data/raw/` legen und
`00_abruf.py` weglassen; dann je Datei eine Manifestzeile mit SHA-256 (`sha256sum datei`) ergänzen.

Schnittstellen zwischen den Schritten (Spalten, Einheiten, wer schreibt/liest): `docs/schnittstellen.md`.
Datenquellen, Skalenniveau, Lücken: `docs/datenkatalog.md`. Übergabetest: `docs/uebergabetest.md`.

## Ablauf

| Schritt | Skript | Ergebnis |
|---|---|---|
| 0 Abruf (optional) | `src/00_abruf.py` | neue SMARD-Wochen nach `data/raw/`, Manifest mit SHA-256 |
| 1 Daten | `src/01_daten.py` | `data/processed/preise.csv`, `ergebnisse/datenpruefung.md` |
| 2 Nächte | `src/02_naechte.py` | Kosten jedes 2-h-Blocks je Nacht, Merkmal Nachtspreizung |
| 3 Zustände | `src/03_zustaende.py` | Preisregime niedrig/mittel/hoch, Holdout-Test, `ergebnisse/zustaende.md` |
| 4 Aktionen | `src/04_aktionen.py` | a0 22 Uhr · a1 feste Uhrzeit · a2 Wochenplanung · a3 Tagesplanung |
| 5 Matrix | `src/05_matrix.py` | Ergebnismatrix, Wahrscheinlichkeiten, Dominanz |
| 6 Regeln | `src/06_regeln.py` | acht Regeln (Skript 310 Teil E), Kipppunkte, EVPI |
| 7 Datengüte | `src/07_datenguete.py` | Mindestbedarf an Wochen, Sensitivität der Empfehlung zu Datenfehlern (ganze Kette 02–06 je Szenario neu, ca. 5 Min.), `ergebnisse/datenguete.md`; Datenkatalog: `docs/datenkatalog.md` |
| 8 Merkmal | `src/08_merkmal.py` | Holdout-Vergleich: Nachtspreizung gegen Jahreszeit und Preisniveau; Krise 2022 als Szenario, `ergebnisse/merkmal.md`; Aufbereitungsprotokoll: `docs/aufbereitung.md` |
| 9 Methode | `src/09_methode.py` | Block-Bootstrap der Matrix, 2–6 Zustände, Risiko- gegen Ungewissheitsregeln, ein- gegen mehrstufig, Fensterlänge a2, verworfene Preisprognose, `ergebnisse/methode.md` |
| 10 Prüfung | `src/10_pruefung.py` | Fehleranalyse (Monat, Wochentag, Regime), Gegenbelege (beste Stunde je Jahr, Trend der Spreizung), Monte-Carlo über alle Annahmen, „Was die Analyse nicht sagt“, `ergebnisse/pruefung.md` |
| 11 Steuerung | `src/11_steuerung.py` | Kennzahl, Warn- und Rücknahmeschwelle, Nachsteuern, rückwirkend und in Szenarien getestet; Nutzen/Aufwand des Wochenberichts, `ergebnisse/steuerung.md` |
| 12 Wochenbericht | `src/12_wochenbericht.py` | Ampel für den Energieeinkauf zur letzten vollständigen Woche, `ergebnisse/wochenbericht.md` |
| 13 Wirtschaftlichkeit | `src/13_wirtschaftlichkeit.py` | Amortisation mit Monte-Carlo, a1 gegen a2 über den Aufwand, Pilot als Entscheidungsbaum mit Kipppunkt, FMEA, `ergebnisse/wirtschaftlichkeit.md` |
| 14 Mehrere Ziele | `src/14_ziele.py` | Kriterien aus Daten, Hygiene-Mindestanforderung, AHP (CR) gegen Scoring mit Kipppunkt, Nutzenfunktion und Risikohaltung, Fragebogen Halbierungsmethode, `ergebnisse/ziele.md` |
| 15 Folien | `src/15_folien.py` | Zahlen und Grafiken, die nur die Kernfolien brauchen (Kennzahlenregister der Folien), `ergebnisse/folien.md` |
| 16 Rechenwege | `src/16_erklaerung.py` | Rechenwege zum Nachvollziehen (eine Nacht bis zur Matrixzelle, acht Regeln, EVPI, AHP), jede Zahl per Assertion an die Ergebnisdatei gebunden, `ergebnisse/erklaerung.md` |
| 17 Sensitivität | `src/17_sensitivitaet.py` | Wie groß müsste ein Datenfehler sein, damit die Wahl kippt? Zellfehler, Kipppunkt Regime-Anteil 48 %, Matrix nur Training/nur Test, `ergebnisse/sensitivitaet.md` (R3) |
| 18 Wochendifferenzen | `src/18_wochendifferenzen.py` | Wochendifferenzen vor dem Test: Verteilung, auffällige Wochen, Autokorrelation, Blocklänge 1–8 im Vergleich, `ergebnisse/wochendifferenzen.md` (R3) |
| 19 Tal-Lage | `src/19_tallage.py` | Eigenes Merkmal Tal-Lage (Anteil der Nächte mit Tal um 3 Uhr) gegen die Preisregime, Training gegen Test; Schnittstelle Matrix → Zielsystem: AHP und Scoring mit 2.000 Bootstrap-Stichproben der Matrix, `ergebnisse/tallage.md` (R3) |

Grafiken: `ergebnisse/grafiken/` (01–23 Analyse, 24–34 Folienfassungen mit großer Schrift, 35 Verteilung unter vier Aufbereitungen, 36 Schlussgrafik für den Bericht). Entscheidungen und Annahmen: `docs/projekttagebuch.md`.

**Abgabe:** Präsentation, Bericht und Verantwortungsnachweise geben wir separat per Mail ab. Dieses Repository enthält Daten, Pipeline, Tests und Ergebnisse.

## Team und Verantwortung

Das Team hat in gemeinsamen Sitzungen am 11.12.2026 und 12.12.2026 zusammengearbeitet. Wer welches Paket verantwortet, steht im Kopf jedes Skripts (`Paketverantwortung`) und in `docs/projekttagebuch.md`.

**Versionsgeschichte:** Gearbeitet wurde an einem Gerät. Vor der Veröffentlichung haben wir den Verlauf zu einem Commit zusammengefasst; den Entstehungsweg mit Datum je Schritt dokumentiert das Projekttagebuch, die Verantwortung je Datei der Kopf jedes Skripts. Den ursprünglichen Verlauf mit Zeitstempel und Anzahl der Commits je Arbeitsschritt zeigt `docs/versionsgeschichte.md`.

| Rolle | Person | Paket | Dateien |
|---|---|---|---|
| R1 Projektleitung | Chiara Schamper | Problem Statement, Denkfallen, Empfehlung, roter Faden | `docs/problem_statement.md`, Folien 1–4 und 14 |
| R2 Daten und IT | Max Fieber | Daten, Aufbereitung, Merkmal und Zustände, Repository, Steuerung | `src/00`–`03`, `07`, `08`, `10`–`12`, `schnittstellen.py`, Folien 5, 6 und 13 |
| R3 Modell | Susan Jaturat | Ergebnismatrix, Regeln, Wert der Information, Sensitivität, Wochendifferenzen, Tal-Lage | `src/05`, `06`, `09` (Bootstrap, Regelklasse), `16` (A mit R2, B, C), `17`–`19`, Folien 7–9 |
| R4 Ziele und Wirtschaftlichkeit | Carolin Krema | AHP und Scoring, Wirtschaftlichkeit, Pilot, FMEA | `src/13`, `14`, Folien 10–12 |

## Daten und Rechtslage
Day-Ahead-Preise DE-LU: Bundesnetzagentur | SMARD.de, Lizenz CC BY 4.0, Abruf 07.11.2026, Daten bis 31.10.2026.
Werksangaben stammen von einem anonymisierten Praxispartner (Molkerei); es sind keine personenbezogenen Daten enthalten.

