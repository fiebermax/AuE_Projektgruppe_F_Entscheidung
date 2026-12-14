# Aufbereitungsprotokoll (K3)

Jede Entscheidung ist Code (Spalte „Wo“). Wirkung = was die Entscheidung an den Daten ändert, gezählt aus `make all`.

| Nr. | Entscheidung | Begründung | Verworfene Alternative | Wirkung | Wo |
|---|---|---|---|---|---|
| 1 | Rohdaten nur nach SHA-256-Prüfung lesen | Jede Abweichung der Rohdaten muss auffallen | ungeprüft einlesen | 253 von 253 Dateien unverändert | `01_daten.py` |
| 2 | Rechnen im UTC-Raster, Nacht über das lokale Kalenderdatum zuordnen | In Umstellungsnächten fehlt keine Stunde, und keine zählt doppelt | lokale Uhrzeit als Schlüssel; „minus 24 h“ (Fehler gefunden: falsche Nacht im März) | 1.764 von 1.764 Nächten vollständig | `02_naechte.py`, Test |
| 3 | Keine Lücke auffüllen, nichts glätten | Es gibt keine Lücken. Ein Auffüllen würde Preise erfinden | lineare Interpolation | 0 Stunden aufgefüllt | `01_daten.py` |
| 4 | Negative Preise behalten | Das sind echte Marktsignale (Vergütung für Abnahme) und keine Fehler | als Ausreißer kappen | 1.862 Stunden behalten, davon 182 nachts | `01_daten.py` |
| 5 | In der Oktobernacht beim doppelten „2 Uhr“ den früheren Start nehmen | Der Schichtplan meint die erste 2 Uhr. Die günstigere zu nehmen wäre Zukunftswissen | den günstigeren Start nehmen | 5 Blöcke in 5 Nächten | `02_naechte.py` |
| 6 | In der Märznacht ohne „2 Uhr“ zur nächsten Stunde ausweichen | So läuft die Uhr. Die Kette darf nicht abbrechen | Nacht verwerfen | betrifft nur Pläne mit Start 2 Uhr; Basisergebnis unverändert | `04_aktionen.py`, Test |
| 7 | Nur volle Wochen Mo–So innerhalb eines Zeitraums | Wochenwerte sind nur dann vergleichbar, und Training und Test vermischen sich nicht | Teilwochen hochrechnen | 253 → 251 volle → 249 Wochen | `03_zustaende.py` |
| 8 | **Eigenes Merkmal Nachtspreizung** (Preis 22–24 Uhr minus günstigster 2-h-Block, Wochenmittel) | Es misst direkt, was ein Verschieben in dieser Woche bringen kann | Jahreszeit, Preisniveau der Nacht | Holdout-R² 0,67 statt 0,23 (Jahreszeit) bzw. −0,10 (Preisniveau) | `03_zustaende.py`, `08_merkmal.py` |
| 9 | Zustandsgrenzen = Terzile nur aus dem Training | Grenzen werden festgelegt, bevor jemand die Testdaten sieht | Grenzen aus allen Daten; feste runde Werte | Test verteilt sich wie Training (χ² = 1,43, p = 0,49) | `03_zustaende.py` |
| 10 | 2022 nicht löschen, sondern als Zustand „Krise“ führen | Ein Ausreißer ist Information über ein mögliches Umfeld | 2022 löschen oder mitkalibrieren | 34 Krisenwochen als Szenario: Ersparnis × 3,1 | `08_merkmal.py` |
| 11 | Wochenplanung braucht 16 Wochen Vorgeschichte | ohne Zukunftswissen: Stichtag Freitag 08:00 | Plan aus allen Daten | 51 → 34 auswertbare Krisenwochen; Training und Test vollständig (104/94) | `04_aktionen.py` |

Wirkung auf die Verteilung: `ergebnisse/grafiken/07_verteilung_zustand.png`; wie stark jede Aufbereitungsentscheidung die Verteilung der Wochenersparnis verschiebt, zeigen `ergebnisse/merkmal.md` C und `ergebnisse/grafiken/35_aufbereitung_verteilung.png` (Bericht Abbildung 3). Nach unserem Merkmal getrennt, liegen die Testwochen in drei klar getrennten Gruppen, nach Jahreszeit überlappen sie stark.
