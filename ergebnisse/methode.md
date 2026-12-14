# Methode (K4): Unsicherheit der Matrix und Prüfung der Methodenklasse

## A. Unsicherheit (Block-Bootstrap, 2000 Stichproben, Blocklänge 4 Wochen, Seed 42)

| Aktion | Bayes € pro Jahr | 95-%-Intervall |
|---|---|---|
| a1 feste Uhrzeit | 61.650 | 55.021 bis 67.656 |
| a2 Wochenplanung | 61.490 | 54.910 bis 67.562 |
| a3 Tagesplanung | 27.831 | 21.205 bis 33.921 |
| a1 − a2 | 160 | -247 bis 439 |

Relativ zum Erwartungswert reicht das Intervall von a1 von -10,8 % bis +9,7 %. Die Normalnäherung in datenguete.md A ist symmetrisch und etwas breiter; beide Wege zeigen dieselbe Größenordnung der Unsicherheit über die Wochen.

Gewinnanteile je Regel über alle Stichproben:

| Regel | Wahl mit allen Daten | a1 | a2 | a3 | a0 |
|---|---|---|---|---|---|
| Maximin | a2 | 2 % | 98 % | 0 % | 0 % |
| Maximax | a1 | 98 % | 2 % | 0 % | 0 % |
| Hurwicz λ=0.5 | a1 | 55 % | 45 % | 0 % | 0 % |
| Laplace | a1 | 74 % | 26 % | 0 % | 0 % |
| Savage-Niehans (max. Bedauern) | a1 | 59 % | 41 % | 0 % | 0 % |
| Bayes (Erwartungswert) | a1 | 73 % | 27 % | 0 % | 0 % |
| Hodges-Lehmann β=0.5 | a2 | 12 % | 88 % | 0 % | 0 % |
| μ − 0.5·σ | a2 | 22 % | 78 % | 0 % | 0 % |

Kernaussage (a1 oder a2 vorn, a3 dahinter, beide > 0) hält in 100,0 % der Stichproben. Ob a1 oder a2 vorn liegt, ist dagegen Zufall: Das Intervall von a1 − a2 schließt 0 ein.

**Gegenprobe ohne Umstellungskosten** (keine Alternative spart im Erwartungswert nach Personal und Bereitschaft mehr als a0, jedes Jahr): In 2.000 von 2.000 Stichproben spart die beste Alternative mehr als a0. Einseitiger Bootstrap-p-Wert < 0,001 (bei 2.000 Stichproben ist (0 + 1) / (2.000 + 1) die kleinste auflösbare Größe), **H₀ verworfen**.

**Nullhypothese H₀ nach Abzug von Personal- und Umstellungskosten** (Leit-H₀: keine Alternative spart im ersten Jahr nach Abzug von Personal, Bereitschaft, Einmalaufwand der Umstellung und Planungsaufwand mehr als a0): Je Stichprobe wird ein Einmalaufwand aus denselben Spannen wie in Schritt 13 gezogen (wirtschaftlichkeit.md A) und für a2 und a3 der Planungsaufwand abgezogen. Erstes Jahr a1: 46.176 bis 61.118 € (95 %), kleinster Wert 42.352 €. In 2.000 von 2.000 Stichproben spart die beste Alternative mehr als a0. Einseitiger Bootstrap-p-Wert < 0,001, **H₀ verworfen**.

## B. Methodenklasse mit Daten geprüft

### B1 Anzahl der Zustände

| Zustände | kleinste Zelle (Wochen) | Holdout-R² a1 | Bayes | Maximin | Siege a1 / a2 / a0+a3 | EVPI € pro Jahr |
|---|---|---|---|---|---|---|
| 1 | 198 | 0,00 | a1 | a1 | 8 / 0 / 0 | 0 |
| 2 | 97 | 0,52 | a1 | a2 | 5 / 3 / 0 | 99 |
| 3 | 60 | 0,67 | a1 | a2 | 5 / 3 / 0 | 205 |
| 4 | 43 | 0,72 | a1 | a2 | 3 / 5 / 0 | 196 |
| 5 | 32 | 0,73 | a1 | a2 | 3 / 5 / 0 | 189 |
| 6 | 26 | 0,74 | a1 | a2 | 4 / 4 / 0 | 221 |

Mit 3 Zuständen erklärt die Matrix im Holdout 0,67 der Streuung. Mehr Zustände bringen höchstens 0,08 dazu, senken aber die kleinste Zelle von 60 auf bis zu 26 Wochen. a0 und a3 gewinnen bei keiner Zustandszahl eine Regel. 3 Zustände sind darum ausreichend, und das Verlegen hängt nicht an dieser Festlegung. Ob a1 oder a2 bei den Regeln vorn liegt, wechselt dagegen mit der Zustandszahl. Das ist ein weiterer Beleg, dass beide gleichwertig sind.

### B2 Risiko- gegen Ungewissheitsregeln

Risikoregeln brauchen stabile Wahrscheinlichkeiten. Die Zustandshäufigkeiten unterscheiden sich zwischen Training und Test nicht (χ²-Homogenitätstest, Kontingenztafel Training gegen Test, χ² = 0,62, p = 0,73). Risikoregeln sind damit zulässig. Ungewissheitsregeln (Maximin, Maximax, Hurwicz, Laplace, Savage) wählen ebenfalls nur a1 oder a2. Die Regelklasse entscheidet also nur zwischen zwei gleichwertigen Aktionen und nicht über das Verlegen.

### B3 Einstufig gegen mehrstufig

Eine zweistufige Entscheidung („erst das Preisregime der Woche erfahren, dann wählen“) ist höchstens den EVPI wert: 205 € pro Jahr, 0,3 % der erwarteten Ersparnis. Einstufig zu entscheiden genügt. Mehrstufig wird es erst bei der Umsetzung (Pilot, dann Ausrollen), siehe Abschnitt Verwertung.

## C. Fensterlänge der Wochenplanung a2

| Fenster (Wochen) | Zeitraum | Wochen | a2 € pro Jahr | a2 − a1 € pro Jahr |
|---|---|---|---|---|
| 4 | training | 104 | 59.864 | -579 |
| 4 | test | 94 | 63.315 | 330 |
| 8 | training | 104 | 59.996 | -447 |
| 8 | test | 94 | 63.568 | 583 |
| 12 | training | 104 | 59.776 | -667 |
| 12 | test | 94 | 63.490 | 506 |
| 16 | training | 104 | 59.702 | -741 |
| 16 | test | 94 | 63.467 | 483 |
| 26 | training | 104 | 60.026 | -417 |
| 26 | test | 94 | 63.473 | 488 |
| 52 | training | 103 | 59.711 | -45 |
| 52 | test | 94 | 63.428 | 444 |

Im Training wäre 52 Wochen am besten, im Test 8 Wochen. Über alle Fenster liegt a2 − a1 zwischen -741 und 583 € pro Jahr, höchstens 1,2 % der Ersparnis. Die Fensterlänge ändert die Wahl nicht. 16 Wochen bleiben gesetzt, ohne Nachoptimieren am Test.

**Befund In-Sample-Vorteil:** Im Training liegt a1 bei jedem Fenster vorn, im Test liegt a2 bei jedem Fenster vorn (Test: 330 bis 583 € pro Jahr). Grund: Die feste Uhrzeit 3 Uhr wurde im Training ausgesucht und passt dort am besten. Fair vergleicht nur der Test. Dort liegt a2 mit Fenster 16 um 483 € pro Jahr vorn (gepaarter t-Test mit effektiver Wochenzahl 94; Autokorrelation der Differenz in den 94 Testwochen ρ = 0,00: p = 0,06). Der Bayes-Vorsprung von a1 in der Gesamtmatrix (160 € pro Jahr) ist darum ein Effekt der Trainingswochen. Beide Aussagen sind klein gegen die Ersparnis von rund 62 T€: a1 und a2 bleiben gleichwertig. Zwischen ihnen entscheiden Aufwand (a1 einfacher) und weitere Ziele (Abschnitt D/F).

## D. Verworfene Alternative: Preisprognose und täglich planen

Selbst eine perfekte Prognose der Nachtpreise brächte gegenüber der festen Uhrzeit nur 4.436 € pro Jahr Strom. Die dafür nötige Rufbereitschaft kostet 38.325 € pro Jahr. Jede echte Prognose liegt unter der perfekten. Ein Prognosemodell ist darum mit Daten verworfen, ohne eines bauen zu müssen.
