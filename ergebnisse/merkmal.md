# Merkmal (K3): Verbessert die Nachtspreizung das Ergebnis messbar?

Training 104 Wochen (Grenzen und Mittelwerte), Test 94 Wochen (Prüfung). Zielgröße: Nettoersparnis je Woche ggü. a0.

## a1 feste Uhrzeit

| Merkmal | Gruppen | RMSE Test € je Woche | R²_oos (Holdout) | R² im Test (nur Einordnung) |
|---|---|---|---|---|
| kein Zustand | 1 | 654 | 0,00 | 0,00 |
| Jahreszeit | 4 | 575 | 0,23 | 0,31 |
| Preisniveau nachts | 3 | 686 | -0,10 | 0,03 |
| Nachtspreizung (unser Merkmal) | 3 | 377 | 0,67 | 0,68 |

## a2 Wochenplanung

| Merkmal | Gruppen | RMSE Test € je Woche | R²_oos (Holdout) | R² im Test (nur Einordnung) |
|---|---|---|---|---|
| kein Zustand | 1 | 644 | 0,00 | 0,00 |
| Jahreszeit | 4 | 564 | 0,23 | 0,31 |
| Preisniveau nachts | 3 | 678 | -0,11 | 0,03 |
| Nachtspreizung (unser Merkmal) | 3 | 376 | 0,66 | 0,68 |

## a3 Tagesplanung

| Merkmal | Gruppen | RMSE Test € je Woche | R²_oos (Holdout) | R² im Test (nur Einordnung) |
|---|---|---|---|---|
| kein Zustand | 1 | 645 | 0,00 | 0,00 |
| Jahreszeit | 4 | 568 | 0,23 | 0,32 |
| Preisniveau nachts | 3 | 674 | -0,09 | 0,03 |
| Nachtspreizung (unser Merkmal) | 3 | 366 | 0,68 | 0,69 |

**Lesart:** Für a1 sinkt der Holdout-Fehler von 654 € (kein Zustand) auf 377 € je Woche (R²_oos 0,67). Die Jahreszeit erreicht nur R²_oos 0,23, das Preisniveau -0,10. Für die Ersparnis zählt der Preisunterschied innerhalb der Nacht und nicht, wie teuer Strom insgesamt ist. Genau das misst unser Merkmal. Mit ihm sind die Zellen der Ergebnismatrix in sich einheitlicher, und jede Zelle sagt mehr aus.

**Unsicherheit und H₀ (Block-Bootstrap über die 94 Testwochen, Blocklänge 4, 2.000 Stichproben, Seed 42):** RMSE mit Nachtspreizung 178 bis 589 € je Woche, ohne Zustand 475 bis 882 €. R²_oos Nachtspreizung 0,52 bis 0,87, Jahreszeit 0,08 bis 0,35 (je 95 %). H₀ „Die Nachtspreizung erklärt die Ersparnis nicht besser als die Jahreszeit“: Der Vorsprung im R² liegt bei 0,27 bis 0,71 und ist in 2.000 von 2.000 Stichproben positiv; einseitiger p-Wert < 0,001, **H₀ verworfen**.

**Blocklänge geprüft:** Die Blocklänge legt fest, wie viel Zusammenhang benachbarter Wochen erhalten bleibt. Das Ergebnis hängt nicht an der Wahl der Blocklänge:

| Blocklänge (Wochen) | R²_oos Nachtspreizung 95 % | Vorsprung vor Jahreszeit, unteres 2,5-%-Quantil | Stichproben mit Vorsprung |
|---|---|---|---|
| 1 | 0,52 bis 0,87 | 0,29 | 2.000 von 2.000 |
| 2 | 0,52 bis 0,87 | 0,29 | 2.000 von 2.000 |
| 4 (Hauptlauf) | 0,52 bis 0,87 | 0,27 | 2.000 von 2.000 |
| 8 | 0,53 bis 0,87 | 0,27 | 2.000 von 2.000 |
| 12 | 0,54 bis 0,86 | 0,26 | 2.000 von 2.000 |

**Warum RMSE in € je Woche als Gütemaß?** Er ist in Geld lesbar und bestraft große Fehlgriffe stärker als der mittlere absolute Fehler (MAE); R²_oos ist derselbe Vergleich relativ zum Modell ohne Zustand (R²_oos = 1 − (RMSE_Merkmal / RMSE_ohne)²) und steht darum daneben.

Hinweis zum Zirkelschluss-Einwand: Die Spreizung hängt am selben Preis wie die Ersparnis. Das ist gewollt: Ein Umweltzustand soll die Ergebnisse trennen. Er ist keine Prognose. Dass niemand das Regime im Voraus kennen muss, zeigt der EVPI von wenigen hundert € pro Jahr (Schritt 6). Die Grenzen stammen nur aus dem Training, der Test liegt in einem anderen Zeitraum.

## Prognostische Gegenprobe (Zustand aus der Vorwoche)

Der Zustand wird hier aus der Spreizung der letzten vollständigen Vorwoche gebildet, ist also vor der Woche bekannt. Terzilgrenzen nur aus dem Training, Messung wie oben im Test (in 2 Wochen nach einer Lücke im Datensatz gilt die Woche davor).

| Aktion | RMSE Test € je Woche | R²_oos (Holdout) |
|---|---|---|
| a1 feste Uhrzeit | 570 | 0,24 |
| a2 Wochenplanung | 558 | 0,25 |
| a3 Tagesplanung | 556 | 0,26 |

**Lesart:** Vorab bekannt erklärt die Spreizung im Test R²_oos 0,24 der Ersparnis von a1, gegenüber 0,67 mit der Spreizung derselben Woche. Das Regime der Vorwoche trifft das Regime der Woche in 57 % der Testwochen. Der Unterschied zeigt, wie viel des R² aus der Nähe zur Zielgröße kommt. Für die Entscheidung zählt das wenig: a1 ist eine feste Uhrzeit und braucht keine Prognose, und perfekte Kenntnis des Regimes wäre nur den EVPI wert (Schritt 6).

## Fehleranalyse: Wo liegt das Merkmal daneben? (a1, Testwochen)

Fehler = tatsächliche Ersparnis der Testwoche minus Trainingsmittel ihres Regimes; positiv heißt, die Woche spart mehr als vorhergesagt.

| Regime | Testwochen | mittlerer Fehler € je Woche | RMSE € je Woche | Anteil am Fehlerquadrat |
|---|---|---|---|---|
| niedrig | 33 | −50 | 173 | 7 % |
| mittel | 26 | −2 | 137 | 4 % |
| hoch | 35 | 133 | 582 | 89 % |

| Halbjahr | Testwochen | mittlerer Fehler € je Woche | RMSE € je Woche |
|---|---|---|---|
| 2025-H1 | 26 | 22 | 170 |
| 2025-H2 | 26 | −72 | 202 |
| 2026-H1 | 26 | 105 | 611 |
| 2026-H2 | 16 | 94 | 339 |

**Lesart:** 89 % des Fehlerquadrats entstehen im Regime hoch. Dort liegt das Merkmal im Mittel zu niedrig (mittlerer Fehler 133 € je Woche, das sind 1,4 Standardfehler, also bei dieser Streuung nicht gesichert). Das oberste Drittel ist nach oben offen; einzelne extreme Wochen sparen weit mehr als das Trainingsmittel. In den Regimen niedrig und mittel bleibt der Fehler bei höchstens 173 € je Woche. Über die Zeit ist die Streuung im Halbjahr 2026-H1 am größten (RMSE 611 €). Über alle Testwochen liegt der mittlere Fehler bei 31 € je Woche. Für die Entscheidung heißt das: Der Fehler sitzt in den teuren Wochen, und dort unterschätzt die Matrix die Ersparnis eher, als dass sie sie überschätzt.

## Ausreißer 2022 als Zustand „Krise“ (34 vollständige Wochen)

| Aktion | normal (Bayes) T€/a | Krise 2022 T€/a | Faktor |
|---|---|---|---|
| a1 feste Uhrzeit | 61,6 | 191,0 | 3,1 |
| a2 Wochenplanung | 61,5 | 190,0 | 3,1 |
| a3 Tagesplanung | 27,8 | 161,7 | 5,8 |

Rangfolge bei Krisenwahrscheinlichkeit q = 0 bis 0,5: beste Aktion q = 0,00: a1, q = 0,10: a1, q = 0,25: a1, q = 0,50: a1. a3 liegt bei jedem q hinten. a3 gewinnt in der Krise relativ am meisten (Faktor 5,8), weil starke Preissprünge innerhalb der Nacht die tägliche Wahl belohnen. Den Abstand holt a3 trotzdem nicht auf.

**Lesart:** Die Krise kippt die Wahl nicht, sie verstärkt sie. In einem Jahr wie 2022 spart das Verlegen rund das 3,1-Fache. Die Maßnahme wirkt also wie eine Versicherung, die gerade in teuren Phasen am meisten bringt. 2022 dient nur als Szenario, Grenzen und Wahrscheinlichkeiten bestimmt es nicht.

## C. Einfluss der Aufbereitung auf die Verteilung (Wochenersparnis Strom a1, Start 3 Uhr gegen 22 Uhr)

| Aufbereitung | Wochen | Mittel € | 5 % | 25 % | Median | 75 % | 95 % |
|---|---|---|---|---|---|---|---|
| unsere Aufbereitung | 198 | 1.185 | 471 | 770 | 1.087 | 1.573 | 2.187 |
| 2022 mitkalibriert | 249 | 1.545 | 482 | 811 | 1.206 | 1.798 | 4.161 |
| negative Preise auf 0 gekappt | 198 | 1.183 | 471 | 770 | 1.087 | 1.573 | 2.186 |
| Ausreißer auf 1/99 % gekappt | 198 | 1.185 | 471 | 770 | 1.087 | 1.573 | 2.187 |

**Lesart:** Negative Preise auf 0 zu kappen ändert das Mittel um -2 € je Woche, das Kappen von Ausreißern um 0 €. Würde 2022 mitkalibriert, stiege das Mittel um 360 € und das 95-%-Quantil von 2.187 auf 4.161 €: Die Krise würde die normale Lage überzeichnen. Darum bleibt 2022 ein eigenes Szenario.
