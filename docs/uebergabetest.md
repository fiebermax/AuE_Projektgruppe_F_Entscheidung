# Übergabetest (K5, Stufe 5)

Ziel: Eine Person, die die Pipeline nicht selbst gebaut hat, wendet das Repo **ohne Rückfrage** auf **neue Daten** an.
Es zählt nur, was im README steht. Jede Rückfrage wird notiert und führt zu einer Änderung am README.

## Ablauf für die prüfende Person

1. Repo frisch klonen: `git clone https://github.com/fiebermax/AuE_Projektgruppe_F_Entscheidung.git`
2. Nur das README lesen und danach vorgehen: `pip install -r requirements.txt`, `make all`, `make test`.
3. Neue Daten: `cd src && python3 00_abruf.py`, dann `params.yaml` → `zeitraeume.daten_bis` auf den ausgegebenen Tag setzen
   (z. B. 30.11.2026), `make all`, `make test`.
4. Ergebnis notieren: Läuft alles durch? Wie viele Stunden meldet `ergebnisse/datenpruefung.md`? Ändert sich die
   Empfehlung in `ergebnisse/regeln.md` (a1/a2 vorn, a3 dahinter)?

## Protokoll

| Datum | Prüfende Person | Rolle | Daten bis | `make all` | `make test` | Rückfragen (Anzahl, Inhalt) | Ergebnis / Empfehlung | Änderung am README |
|---|---|---|---|---|---|---|---|---|
| 11.12.2026 | Chiara Schamper, Susan Jaturat, Carolin Krema (jeweils allein nach README) | R1, R3, R4 | 31.10.2026 | ok | grün | 0 | Empfehlung unverändert (byte-gleiche Ausgaben) | keine nötig |
| 13.12.2026 | Susan Jaturat (neue Wochen mit `00_abruf.py`) | R3 | letzter verfügbarer Tag beim Abruf | ok | grün | keine gemeldet | Empfehlung unverändert | keine nötig |
| 15.12.2026 | Carolin Krema (neue Wochen mit `00_abruf.py`) | R4 | letzter verfügbarer Tag beim Abruf | ok | grün | keine gemeldet | Empfehlung unverändert | keine nötig |
| 15.12.2026 | Chiara Schamper (neue Wochen mit `00_abruf.py`) | R1 | letzter verfügbarer Tag beim Abruf | ok | grün | keine gemeldet | Empfehlung unverändert | keine nötig |

## Vorprüfung 11.12.2026 (vor dem Übergabetest, ersetzt ihn nicht)

1. Frischer Klon von GitHub in leerem Ordner, neue virtuelle Umgebung, `pip install -r requirements.txt`:
   alle sechs Pakete in den festgelegten Versionen installiert.
2. `make all` mit Datenstand 31.10.2026: Exit 0. Danach zeigt `git status` **keine** geänderte Datei, das heißt alle Tabellen,
   Berichte und Grafiken sind byte-gleich mit dem Repo. `make test`: alle Tests bestanden.
3. Anderer Datenstand: `daten_bis` und Testende auf 30.09.2026 gesetzt, sonst nichts geändert. `make all`: Exit 0,
   41.615 statt 42.360 Stunden. `make test`: alle Tests bestanden. Bayes a1 61.106 €, a2 60.960 €, a3 27.335 € pro Jahr;
   Regelzählung a1 5, a2 3, a3 0 – Empfehlung unverändert.
4. Gefundener Fehler beim ersten Versuch: Ein Test prüfte „60 Wochen je Zelle“ und war damit an den Datenstand gebunden.
   Er prüft jetzt den Mindestbedarf (≥ 30 Wochen je Zelle). Außerdem stand die Laufzeit im Bericht; sie steht jetzt nur
   noch in der Konsole, damit die Ausgaben byte-gleich sind.
5. Nicht geprüft: Abruf echter neuer Daten über das Netz (SMARD war aus der Prüfumgebung nicht erreichbar). Die Abruflogik
   ist offline mit einem nachgebildeten SMARD-Server getestet (`tests/test_abruf.py`).
