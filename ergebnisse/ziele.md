# Mehrere Ziele und Risikohaltung (Skript 310 Teil D/F)

## A. Kriterien aus den Daten (Training + Test)

| Aktion | Ersparnis € pro Jahr | Hygiene-Puffer bis 06 Uhr, schlechteste Nacht (h) | Nächte unter 1 h Puffer | Nachtbelastung (h zwischen 0 und 5 Uhr je Nacht) | Planbarkeit (gleiche Startzeit wie Vornacht) | Planungsaufwand h pro Jahr |
|---|---|---|---|---|---|---|
| a0 22 Uhr | 0 | 6 | 0,0 % | 0,00 | 100,0 % | 0 |
| a1 fest 3 Uhr | 61.650 | 1 | 0,0 % | 2,00 | 100,0 % | 0 |
| a2 wöchentlich | 61.490 | 0 | 12,6 % | 1,87 | 50,3 % | 39 |
| a3 täglich | 27.831 | 0 | 16,2 % | 1,79 | 29,8 % | 91 |
| a2' wöchentlich, Start ≤ 3 Uhr | 61.569 | 1 | 0,0 % | 2,00 | 60,7 % | 39 |
| a3' täglich, Start ≤ 3 Uhr | 26.820 | 1 | 0,0 % | 1,96 | 40,3 % | 91 |

## B. Mindestanforderung Hygiene

Zulässig ist nur, was in jeder Nacht mindestens 1 h vor Produktionsstart fertig ist. a2 und a3 verletzen das in 12,6 % bzw. 16,2 % der Nächte (Start 4 Uhr). Darum sind sie zusätzlich mit Startverbot nach 3 Uhr gerechnet (a2', a3'): Ersparnis 61.569 bzw. 26.820 € pro Jahr (ohne Startverbot 61.490 bzw. 27.831 €). Die Auflage kostet a2 also 0 € pro Jahr: Die späten Starts bringen a2 über Training und Test nichts. Zulässig und verglichen: a0 22 Uhr, a1 fest 3 Uhr, a2' wöchentlich, Start ≤ 3 Uhr, a3' täglich, Start ≤ 3 Uhr.

## C. AHP gegen einfaches Scoring

**Kriterien:** Ersparnis, Nachtbelastung, Planbarkeit, Planungsaufwand. Der Hygiene-Puffer ist Mindestanforderung (Abschnitt B) und wird nicht zusätzlich gewichtet. Er hinge an derselben Startzeit wie die Nachtbelastung (Korrelation je Nacht r = -0,85) und zählte sonst doppelt.

Paarvergleich (Teamvorschlag, ein Konsensurteil je Paar, daher keine Aggregation nötig): λ_max = 4,043, CI = 0,014, **CR = 0,016** (≤ 0,1, konsistent).

| Kriterium | AHP-Gewicht | Scoring-Gewicht |
|---|---|---|
| Ersparnis | 52,2 % | 53,3 % |
| Nachtbelastung | 20,0 % | 20,0 % |
| Planbarkeit | 20,0 % | 13,3 % |
| Planungsaufwand | 7,8 % | 13,3 % |

| Aktion | AHP-Nutzwert | Rang | Scoring-Nutzwert | Rang |
|---|---|---|---|---|
| a1 fest 3 Uhr | 0,800 | 1 | 0,800 | 1 |
| a2' wöchentlich, Start ≤ 3 Uhr | 0,635 | 2 | 0,654 | 2 |
| a0 22 Uhr | 0,478 | 3 | 0,467 | 3 |
| a3' täglich, Start ≤ 3 Uhr | 0,232 | 4 | 0,236 | 4 |

Mit dem AHP-Vorschlag liegt a1 vor a0 (0,800 zu 0,478), beim einfachen Scoring vorn (0,800 zu 0,467). **Kipppunkt:** a1 liegt vor a0, sobald die Ersparnis mindestens 29,5 % des Gewichts bekommt (AHP-Vorschlag: 52,2 %, Abstand 22,7 Prozentpunkte). Zwischen a1 und a0 entscheidet allein, ob die Ersparnis schwerer wiegt als die Nachtbelastung; Planbarkeit und Aufwand sind bei beiden gleich. Die Werte sind linear zwischen schlechtester und bester zulässiger Aktion skaliert; kommt eine Aktion hinzu, ändern sich die Skalen (bekannte Schwäche, Rangumkehr), darum steht der Kipppunkt dabei.

**Sensitivität (frühere Fassung mit Hygiene-Puffer als fünftem Kriterium, CR = 0,013):** a1 0,608 gegen a0 0,593; Kipppunkt 39,8 % bei 40,7 % Gewicht. Die Doppelzählung hatte den Abstand künstlich auf 0,9 Prozentpunkte verengt.

**Dieselbe Abwägung in Euro:** Die Verlegung bringt 169 € je Nacht, also 28,2 € je Person und Stunde Arbeit zwischen 0 und 5 Uhr (3 Personen × 2 h). Eine Tiefnachtzulage von 10 € je Stunde (Diskussionsvorschlag) kostet 21.900 € pro Jahr; es blieben 39.750 €. So wird die Belastung bezahlt ausgeglichen statt nur gewichtet (FMEA Rang 1).

**Falls der Partner 2 h Puffer verlangt:** Dann ist die feste Stunde 2 Uhr (Ende 4 Uhr). Sie spart 60.269 € pro Jahr, -2,2 % gegenüber 3 Uhr. Die Empfehlung bleibt, nur die Uhrzeit rückt eine Stunde vor.

## D. Nutzenfunktion und Risikohaltung

Exponentielle Nutzenfunktion über die Ergebnismatrix (x_min = -62 €, x_max = 93.809 €). ρ ist die Risikotoleranz: klein = risikoscheu, ∞ = risikoneutral (dann gleich Bayes).

| ρ € | a0 22 Uhr | a1 fest 3 Uhr | a2 wöchentlich | a3 täglich | a1 − a2 | Wahl |
|---|---|---|---|---|---|---|
| 2.000 | 0,031 | 1,000 | 1,000 | 0,657 | 0,0000 | a1 ≈ a2 |
| 5.000 | 0,012 | 1,000 | 1,000 | 0,653 | 0,0000 | a1 ≈ a2 |
| 10.000 | 0,006 | 0,987 | 0,988 | 0,621 | -0,0007 | a1 ≈ a2 |
| 20.000 | 0,003 | 0,923 | 0,924 | 0,542 | -0,0015 | a1 ≈ a2 |
| 50.000 | 0,001 | 0,793 | 0,794 | 0,419 | -0,0008 | a1 ≈ a2 |
| 100.000 | 0,001 | 0,728 | 0,728 | 0,360 | 0,0002 | a1 ≈ a2 |
| ∞ | 0,001 | 0,657 | 0,656 | 0,297 | 0,0017 | a1 ≈ a2 |

Kipppunkt: Unterhalb ρ* ≈ 85.654 € liegt a2 vorn, darüber a1, aber nie um mehr als 0,002 Nutzenpunkte (Spalte a1 − a2). a0 und a3 liegen bei jeder Risikohaltung hinten. Risikoscheu verschiebt also höchstens die Wahl zwischen den gleichwertigen a1 und a2, und dort entscheidet der Aufwand (Schritt 13).

### Halbierungsmethode: Fragebogen für den Entscheider

1. „Sie erhalten mit je 50 % 0 € oder 93.809 € Ersparnis pro Jahr. Welcher sichere Betrag wäre Ihnen gleich lieb?“ → Sicherheitsäquivalent SE₁ (u = 0,5).
2. „50/50 zwischen x_min und SE₁?“ → SE₂ (u = 0,25). 3. „50/50 zwischen SE₁ und x_max?“ → SE₃ (u = 0,75).
4. Aus SE₁ folgt ρ (`rho_aus_sicherheitsaequivalent` in `src/14_ziele.py`); SE₂ und SE₃ prüfen, ob die exponentielle Form passt. Beispiel: SE₁ = 40.000 € ergibt ρ = 157.944 €.

Einsatz: Die Werksleitung beantwortet die drei Fragen in der Beschlusssitzung vor dem Pilotstart. Bis dahin zeigt Tabelle D, dass die Wahl bei keiner Risikotoleranz zwischen a0/a3 und a1/a2 kippt; die Antworten können nur die Wahl zwischen den gleichwertigen a1 und a2 verschieben.
