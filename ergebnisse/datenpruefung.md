# Datenprüfung

Quelle: Bundesnetzagentur | SMARD.de, Day-Ahead DE-LU, Filter 4169, stündlich, CC BY 4.0

Rohdateien geprüft (SHA-256 = Manifest): 253 von 253

| Schritt | Regel | vorher | nachher | betroffen |
|---|---|---|---|---|
| Dubletten | gleiche UTC-Stunde, gleicher Preis: eine bleibt; anderer Preis: Abbruch | 42504 | 42504 | 0 |
| Zeitraum | lokales Datum 2022-01-01 bis 2026-10-31 | 42504 | 42360 | 144 |
| Vollständigkeit | lückenloses UTC-Stundenraster, nichts aufgefüllt | 42360 | 42360 | 0 |
| Plausibilität | -500 ≤ Preis ≤ 5000 €/MWh | 42360 | 42360 | 0 |

Ergebnis: 42360 Stunden, 2022-01-01 bis 2026-10-31, Preis min -500,00 / max 936,28 €/MWh
