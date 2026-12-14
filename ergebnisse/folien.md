# Kennzahlen der Kernfolien (nur hier berechnete Zahlen)

## Folie 2: Warum gibt es etwas zu entscheiden?

Datenbasis: 1395–1399 Nächte je Startstunde, 01.01.2023–30.10.2026 (ohne Krisenjahr 2022).

| Start | Ø Preis 2-h-Block €/MWh | 25 % | 75 % |
|---|---|---|---|
| 22 Uhr | 103,6 | 84,9 | 118,9 |
| 23 Uhr | 95,0 | 77,7 | 111,3 |
| 0 Uhr | 89,8 | 73,0 | 107,1 |
| 1 Uhr | 85,4 | 68,9 | 102,8 |
| 2 Uhr | 83,1 | 66,5 | 100,7 |
| 3 Uhr | 82,5 | 66,2 | 100,3 |
| 4 Uhr | 85,9 | 70,2 | 103,7 |

- 22 Uhr (heute) ist mit Ø 103,6 €/MWh der teuerste Start der Nacht, 3 Uhr mit Ø 82,5 €/MWh der günstigste (20 % billiger).
- Erwartete Ersparnis a1 fest 61.650 € gegen a2 wöchentlich 61.490 € pro Jahr: Abstand 160 € = 0,3 % (Quelle: ergebnisse/regeln.csv).

## Folie 3: Was kostet Warten? (R1)

- Jede Woche, die der Beschluss später fällt, kostet im Erwartungswert 1.186 € (a1 61.650 € pro Jahr / 52).
- Der Mehraufwand des Piloten (2.000 €, params.yaml → pilot) entspricht 1,7 Wochen Ersparnis.

## Folie 4: Kipppunkt Tiefnachtzulage (R1)

- Eine Zulage je Person und Stunde zwischen 0 und 5 Uhr zehrt die Ersparnis von a1 vollständig auf ab 28,2 € je Stunde (3 Personen × 2 h je Nacht); bei 2 Personen ab 42,2 €, bei 4 Personen ab 21,1 €.
- Der Kipppunkt liegt beim 2,8-Fachen des Diskussionsvorschlags von 10 € je Stunde.

## Erfolgsmaß im Vergleich: Preis je MWh gegen Nettoersparnis (R1)

Training und Test (198 Wochen), Strommenge 8 MWh je Nacht.

| Aktion | Ø Strompreis der Reinigung €/MWh | Rang nach €/MWh | Nettoersparnis € pro Jahr | Rang nach Nettoersparnis |
|---|---|---|---|---|
| a0 | 103,5 | 4 | 0 | 4 |
| a1 | 82,3 | 2 | 61.650 | 1 |
| a2 | 82,4 | 3 | 61.490 | 2 |
| a3 | 80,8 | 1 | 27.831 | 3 |

Nach dem Preis je MWh läge a3 vorn, nach der Nettoersparnis a1. a3 kauft den billigsten Strom, verliert ihn aber über Zuschläge und Rufbereitschaft; darum ist die Nettoersparnis in € das Erfolgsmaß.

## Folie 4: Ankereffekt

- Spanne statt fester Zahl (Monte-Carlo über alle unsicheren Annahmen, nicht Bootstrap): a1 5–95 % 47,8 bis 75,5 T€ pro Jahr (pruefung_monte_carlo.csv, 10.000 Ziehungen).

## Folie 7: Ergebnismatrix und H₀

- H₀ (keine Alternative spart im Erwartungswert mehr als a0): In 2.000 von 2.000 Bootstrap-Stichproben spart die beste Alternative mehr als a0 (Quelle: methode_bootstrap.csv).
- Täglich planen (a3) bringt im Erwartungswert 33.819 € pro Jahr weniger als a1 (27.831 statt 61.650 €); a1 und a2 dominieren a3 in jedem Regime.
- Auf den Folien in T€: a1 61,6, a2 61,5, a3 27,8, Abstand a1 − a3 33,8 T€.
- Wahrscheinlichkeiten (wahrscheinlichkeiten.csv): niedrig 0,343 (68 von 198 Wochen), mittel 0,303 (60 von 198 Wochen), hoch 0,354 (70 von 198 Wochen); Summe 1,000. Mit auf zwei Stellen gerundeten p ergäbe sich für a1 61,0 T€, mit drei Stellen 61,7 T€; gerechnet wird ungerundet (A 15 zeigt die Brüche).

## Folie 8: Entscheidungsregeln

- Mit allen Daten wählen 5 von 8 Regeln a1 fest, 3 a2 wöchentlich (a2: Maximin, Hodges-Lehmann β=0.5, μ − 0.5·σ).
- Stabil im Bootstrap (≥ 95 % gleiche Wahl): Maximin, Maximax; alle anderen schwanken.
- Hurwicz-Kipppunkt λ* = 0,43 (Schnitt der Hurwicz-Geraden von a1 und a2; regeln.md: 3 Stellen).

## Folie 9: Wert der Information

- EVPI (Preisregime der Woche vorher kennen): 205 € pro Jahr = 0,3 % der erwarteten Ersparnis von a1.
- Perfekte Nachtpreis-Prognose (a3 statt a1, nur Strom): 4.436 € pro Jahr; Rufbereitschaft kostet 38.325 € pro Jahr (8,6-fach).
- Tägliche Planung lohnt erst bei einer Bereitschaft unter 1,4 % des Stundensatzes (angesetzt 12,5 %).

## Folie 10: Mehrere Ziele

- AHP-Nutzwert (Summe der Beiträge, ziele_beitraege.csv): a1 0,800, a2' 0,635, a0 0,478, a3' 0,232. Gleiche Werte wie ziele.md C.

## Folie 11: Wann kippt die Wahl?

- 3 Uhr liegt vor 22 Uhr, sobald die Ersparnis mindestens 29,5 % des Gewichts bekommt (AHP-Vorschlag 52,2 %, Abstand 22,7 Prozentpunkte).
- Beste Startstunde je Jahr (pruefung.md B1): 5 von 5 Jahren 3 Uhr.

## Folie 12: Umsetzung

- Pilot gegen direkt (pilot.csv): Erwartungswert 149.303 gegen 148.780 €; schlechtester Fall 1.705 gegen -13.115 €.
- FMEA Rang 1: Team lehnt Samstagmorgen ab (Freitagnacht) (RPZ 75).
- In T€: Pilot 149,3, direkt 148,8; schlechtester Fall 1,7 gegen -13,1 T€; Pilot lohnt ab q* = 11,9 % Problemwahrscheinlichkeit.

## Folie 13: Steuerung

- Rückwirkend 198 Wochen: 11 Warnungen (< 695 €), 0 Rücknahmen.
- Nachttal kehrt sich um: Verlust mit Regel 2.893 € statt 56.692 € (steuerung_szenarien.csv), in T€ 2,9 statt 56,7.
