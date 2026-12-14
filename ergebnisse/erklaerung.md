# Rechenwege zum Nachvollziehen (Anhang der Präsentation)

## A. Ergebnisfunktion: von einer Nacht zur Zelle der Matrix (a1 fest 3 Uhr gegen a0 22 Uhr)

**Schritt 1, eine Nacht (12.03.2025, 8 MWh = 4 MW × 2 h):**

| | Start | Ø Preis €/MWh | Strom € | Personal € | gesamt € |
|---|---|---|---|---|---|
| a0 heute | 22 Uhr | 114,95 | 919,64 | 262,50 | 1.182,14 |
| a1 fest | 3 Uhr | 97,53 | 780,24 | 262,50 | 1.042,74 |

Ersparnis der Nacht = 1.182,14 − 1.042,74 = **139,40 €**. Der Personalanteil ist gleich, weil beide Blöcke vollständig zwischen 22 und 6 Uhr liegen (Nachtzuschlag 25 %).

**Schritt 2, die Woche ab 10.03.2025:** Summe der 7 Nächte = **766,68 €**; die Woche gehört zum Regime **niedrig**.

**Schritt 3, die Zelle:** Mittel aller 68 Wochen im Regime niedrig = 642,65 € je Woche, × 52 = **33.418 €** pro Jahr (matrix.csv: 33.418 €).

**Schritt 4, der Erwartungswert:** 68/198 × 33.418 + 60/198 × 56.126 + 70/198 × 93.809 = **61.649,6 €** pro Jahr. Gerundet sind die Wahrscheinlichkeiten 0,343, 0,303 und 0,354; gerechnet wird mit den Brüchen, darum 61,6 T€ (regeln.csv rundet auf 61.650 €).

## B. Die acht Regeln an a1 und a2 (€ pro Jahr, Zeilen der Ergebnismatrix)

a1 = (33.418, 56.126, 93.809), a2 = (34.015, 55.830, 93.032), p = (0,343, 0,303, 0,354).

| Regel | Formel | a1 | a2 | Wahl |
|---|---|---|---|---|
| Maximin | min der Zeile | 33.418 | 34.015 | a2 |
| Maximax | max der Zeile | 93.809 | 93.032 | a1 |
| Hurwicz λ = 0,5 | λ · max + (1 − λ) · min | 63.614 | 63.524 | a1 |
| Laplace | Mittel der Zeile (gleiche p) | 61.118 | 60.959 | a1 |
| Savage-Niehans | größtes Bedauern (Spaltenbestes − Zelle) | 597 | 777 | a1 |
| Bayes | Σ p · Zelle | 61.650 | 61.490 | a1 |
| Hodges-Lehmann β = 0,5 | β · Bayes + (1 − β) · min | 47.534 | 47.753 | a2 |
| μ − 0,5·σ | Bayes − k · Standardabweichung | 48.916 | 49.033 | a2 |

Die Zahlen entsprechen regeln.csv (Prüfung im Code). a0 und a3 sind dominiert und darum hier weggelassen.

## C. Wert der perfekten Information (EVPI)

| Regime | p | beste Aktion | beste Zelle € |
|---|---|---|---|
| niedrig | 0,343 | a2 | 34.015 |
| mittel | 0,303 | a1 | 56.126 |
| hoch | 0,354 | a1 | 93.809 |

Erwartungswert mit perfekter Information = Σ p · beste Zelle = **61.855 €**. Bester Erwartungswert ohne Information (a1) = 61.650 €. EVPI = 61.855 − 61.650 = **205 €** pro Jahr, also 0,3 % der erwarteten Ersparnis.

## D. AHP Schritt für Schritt

**Paarvergleich** (Zeile gegen Spalte; 3 = etwas wichtiger, 5 = deutlich wichtiger):

| | Ersparnis | Nachtbelastung | Planbarkeit | Planungsaufwand |
|---|---|---|---|---|
| Ersparnis | 1 | 3 | 3 | 5 |
| Nachtbelastung | 0,33 | 1 | 1 | 3 |
| Planbarkeit | 0,33 | 1 | 1 | 3 |
| Planungsaufwand | 0,20 | 0,33 | 0,33 | 1 |

**Gewichte** = normierter Eigenvektor zum größten Eigenwert: Ersparnis 52,2 %, Nachtbelastung 20,0 %, Planbarkeit 20,0 %, Planungsaufwand 7,8 %.

**Konsistenz:** λ_max = 4,043; CI = (λ_max − n) / (n − 1) = (4,043 − 4) / 3 = 0,014; Zufallsindex RI für n = 4: 0,90 (Saaty); CR = CI / RI = **0,016** (Grenze 0,1).

