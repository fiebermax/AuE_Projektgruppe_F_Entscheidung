# Ergebnismatrix: Nettoersparnis gegenüber a0 in € pro Jahr

## Training + Test (Modell)

| Aktion | niedrig | mittel | hoch |
|---|---|---|---|
| a0 Unterlassen (22 Uhr) | 0 | 0 | 0 |
| a1 Feste Uhrzeit | 33.418 | 56.126 | 93.809 |
| a2 Wochenplanung | 34.015 | 55.830 | 93.032 |
| a3 Tagesplanung | -62 | 21.708 | 60.176 |

## nur Test 2025–10/2026 (Holdout)

| Aktion | niedrig | mittel | hoch |
|---|---|---|---|
| a0 Unterlassen (22 Uhr) | 0 | 0 | 0 |
| a1 Feste Uhrzeit | 32.089 | 56.058 | 97.259 |
| a2 Wochenplanung | 33.595 | 56.106 | 97.101 |
| a3 Tagesplanung | -913 | 21.697 | 63.562 |

## nur Training 2023–24

| Aktion | niedrig | mittel | hoch |
|---|---|---|---|
| a0 Unterlassen (22 Uhr) | 0 | 0 | 0 |
| a1 Feste Uhrzeit | 34.670 | 56.178 | 90.359 |
| a2 Wochenplanung | 34.410 | 55.618 | 88.962 |
| a3 Tagesplanung | 741 | 21.716 | 56.790 |

Wahrscheinlichkeiten (Training + Test): niedrig 0.343 (68 Wochen), mittel 0.303 (60 Wochen), hoch 0.354 (70 Wochen)

Dominanz (i dominiert k): a1 ≻ a0, a1 ≻ a3, a2 ≻ a0, a2 ≻ a3

## Vertragsfall als Umweltzustand (R3)

Hauptfall: nachts 100 % Day-Ahead (vom Entscheider am 11.12.2026 bestätigt). Vertragsfall: nur 30 % der Reinigung am Spot, der Rest im Festpreisband; das Verschieben wirkt dann nur auf 30 % der Strommenge, Personal und Bereitschaft bleiben gleich. Nettoersparnis gegenüber a0 in € pro Jahr.

| Aktion | niedrig (100 %) | mittel (100 %) | hoch (100 %) | niedrig (30 %) | mittel (30 %) | hoch (30 %) | Bayes 100 % | Bayes 30 % |
|---|---|---|---|---|---|---|---|---|
| a0 Unterlassen (22 Uhr) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| a1 Feste Uhrzeit | 33.418 | 56.126 | 93.809 | 10.110 | 16.838 | 28.143 | 61.650 | 18.524 |
| a2 Wochenplanung | 34.015 | 55.830 | 93.032 | 10.289 | 16.749 | 27.909 | 61.490 | 18.476 |
| a3 Tagesplanung | -62 | 21.708 | 60.176 | -26.604 | -20.353 | -8.756 | 27.831 | -18.400 |

Dominanz über alle sechs Zustände: a1 ≻ a0, a1 ≻ a3, a2 ≻ a0, a2 ≻ a3. In allen sechs Zuständen sparen: a1 und a2; im Vertragsfall in jedem Regime mit Verlust: a3. Bayes wählt im Hauptfall a1 (61.650 €), im Vertragsfall a1 (18.524 €). Über alle Wahrscheinlichkeiten q des Vertragsfalls von 0 bis 1 wählt Bayes: a1. Die Wahl hängt damit nicht an der Vertragsfrage, nur die Höhe der Ersparnis.

## Stabilitätsprüfung: Training gegen Test (R3)

Gleiche Wahrscheinlichkeiten p (Training + Test), Matrix je Zeitraum getrennt.

| Prüfung | nur Training 2023–24 | nur Test 2025–10/2026 |
|---|---|---|
| Erwartungswert a1 / a2 / a3 € | 60.876 / 60.123 / 26.913 | 62.393 / 62.868 / 28.733 |
| a1 und a2 sparen in jedem Regime | ja | ja |
| a3 von a1 und a2 dominiert | ja | ja |
| Regime, in denen a1 vor a2 liegt | niedrig, mittel, hoch (3 von 3) | hoch (1 von 3) |

Ergebnis: Verlegen spart und a3 bleibt dominiert in beiden Zeiträumen; stabil. Die Reihenfolge von a1 und a2 wechselt dagegen zwischen den Zeiträumen; die Daten trennen fest und wöchentlich nicht (gleicher Befund wie Schritt 9).
