# Prüfung (K6): Fehleranalyse, Gegenbelege, Monte-Carlo, Grenzen

## A. Fehleranalyse: Wo verliert die feste Uhrzeit (a1, 3 Uhr) gegen 22 Uhr?

1386 Nächte (Training + Test). a1 spart im Mittel 169 € je Nacht. In 5,4 % der Nächte ist 3 Uhr teurer als 22 Uhr; der größte Verlust einer Nacht beträgt 273 €, der größte Gewinn 1.768 €.

| Monat | Nächte | Ø Ersparnis € je Nacht | Anteil Verlustnächte |
|---|---|---|---|
| Jan | 118 | 141 | 11,0 % |
| Feb | 113 | 107 | 5,3 % |
| Mär | 124 | 130 | 7,3 % |
| Apr | 120 | 136 | 8,3 % |
| Mai | 124 | 163 | 8,9 % |
| Jun | 120 | 271 | 0,8 % |
| Jul | 124 | 238 | 0,0 % |
| Aug | 124 | 187 | 0,8 % |
| Sep | 120 | 174 | 5,0 % |
| Okt | 118 | 180 | 5,9 % |
| Nov | 90 | 132 | 5,6 % |
| Dez | 91 | 155 | 6,6 % |

| Wochentag (Abend) | Ø Ersparnis € je Nacht | Anteil Verlustnächte |
|---|---|---|
| Mo | 170 | 1,5 % |
| Di | 167 | 4,0 % |
| Mi | 176 | 6,1 % |
| Do | 182 | 3,5 % |
| Fr | 112 | 14,6 % |
| Sa | 178 | 3,5 % |
| So | 200 | 4,5 % |

| Preisregime | Ø Ersparnis € je Nacht | Anteil Verlustnächte | Ø Abstand zum besten Block (ohne Bereitschaft) € |
|---|---|---|---|
| niedrig | 92 | 9,5 % | 13 |
| mittel | 154 | 4,3 % | 10 |
| hoch | 258 | 2,4 % | 13 |

**Lesart:** Verlustnächte gibt es am häufigsten im Regime „niedrig“ (9,5 %), im Jan (11,0 %) und am Fr-Abend (14,6 %). In flachen Nächten bringt das Verlegen wenig, kostet aber auch fast nichts. Der Freitag fällt auf, weil der Block um 3 Uhr schon auf Samstag liegt: Das Team bekommt dann den Wochenendzuschlag statt des Nachtzuschlags. Am Sonntag ist es umgekehrt (22 Uhr ist noch Sonntag, 3 Uhr schon Montag), darum spart der Sonntag am meisten. Über die Woche gleicht sich das für das Unternehmen aus (Mittel 0 €). **Für das Team** heißt a1 aber: Arbeit am frühen Samstagmorgen statt am Freitagabend. Das gehört in die Abstimmung mit dem Betriebsrat (K7).

## B. Gegenbelege

### B1 Ist 3 Uhr in jedem Jahr gut?

Ersparnis ggü. 22 Uhr in € pro Jahr je Startstunde (inkl. Personal):

| Jahr | 22 Uhr | 23 Uhr | 0 Uhr | 1 Uhr | 2 Uhr | 3 Uhr | 4 Uhr | beste Stunde |
|---|---|---|---|---|---|---|---|---|
| 2022 | 0 | 59.081 | 97.475 | 129.266 | 147.784 | 152.349 | 127.529 | 3 Uhr |
| 2023 | 0 | 25.706 | 42.540 | 55.682 | 63.896 | 66.607 | 56.490 | 3 Uhr |
| 2024 | 0 | 21.463 | 34.447 | 46.378 | 52.859 | 54.045 | 45.059 | 3 Uhr |
| 2025 | 0 | 22.808 | 36.256 | 48.170 | 53.871 | 53.968 | 42.938 | 3 Uhr |
| 2026 | 0 | 31.930 | 49.606 | 63.825 | 71.937 | 73.557 | 64.336 | 3 Uhr |

3 Uhr ist in jedem Jahr die beste Startstunde, auch 2022, 2025 und 2026, die bei der Wahl der Stunde nicht verwendet wurden. Die Stunde ist kein Zufallsfund, sondern ein stabiles Muster: Das Preistal der Nacht liegt in jedem Jahr bei 3 bis 5 Uhr.

### B2 Schrumpft der Vorteil?

Trend der mittleren Nachtspreizung je Quartal 2023 bis 2026: 0,69 €/MWh pro Jahr (95-%-Konfidenzintervall -2,35 bis 3,72, p = 0,63, 15 Quartale), bei einem Mittel von 22,4 €/MWh. Ein Rückgang ist nicht belegt. Mehr Batteriespeicher und flexible Lasten können die Nachttäler künftig glätten. Der Steuerungsteil überwacht darum die Spreizung laufend und legt eine Rücknahmeschwelle fest (K7).

## C. Monte-Carlo über alle unsicheren Annahmen (10.000 Ziehungen, Seed 42)

Gleichzeitig gezogen: Leistung 3–5 MW (4 MW ist Auskunft, nicht gemessen), 2–4 Personen, 30–45 €/h, Bereitschaft 0–25 % des Stundensatzes (je gleichverteilt). Die Zuschläge wirken nur über den Personalunterschied, der im Mittel 0 € ist.

| Aktion | Median € pro Jahr | 5-%-Quantil | 95-%-Quantil | P(Ersparnis > 0) |
|---|---|---|---|---|
| a1 | 61.598 | 47.771 | 75.509 | 100,0 % |
| a2 | 61.439 | 47.647 | 75.313 | 100,0 % |
| a3 | 28.346 | -29.023 | 66.648 | 79,7 % |

Kernaussage hält in 94,1 % der Ziehungen. a3 liegt nur vorn, wenn die Bereitschaft fast nichts kostet (höchstens 2,6 % des Stundensatzes). Der Spot-Anteil nachts ist auf 100 % bestätigt und wird nicht gezogen. Die Ersparnis selbst schwankt vor allem mit der Leistung; diese Spanne nutzt K7.

## D. Was die Analyse nicht sagt

1. **Ob 3 Uhr betrieblich trägt.** Rüstzeiten und das Hygieneergebnis selbst sind nicht modelliert. Gerechnet ist nur die Mindestanforderung: 3–5 Uhr endet 1 h vor Produktionsbeginn, vom Praxispartner am 11.12.2026 als ausreichend bestätigt (Schritt 14). Ob die Proben nachts gleich gut sind, misst erst der Pilot (FMEA, Schritt 13).
2. **Wie hoch die Nachtlast wirklich ist.** 4 MW × 2 h ist Auskunft, nicht gemessen. Die Ersparnis skaliert linear mit der Strommenge; die Wahl ändert sich zwischen halber und 1,25-facher Menge nicht (Schritt 7).
3. **Ob die Preise so bleiben.** Gemessen ist 2023 bis 10/2026. Ein Trend ist nicht belegt (0,69 €/MWh pro Jahr), aber Speicherausbau kann die Täler glätten.
4. **Ob a1 oder a2 besser ist.** Der Unterschied ist kleiner als die Unsicherheit (Schritte 7 und 9).
5. **Was eine Viertelstunden-Planung brächte.** Die Daten sind stündlich; Starts zur Viertelstunde sind nicht bewertet (eher zusätzliche Ersparnis).
6. **Kausalität.** Der Zusammenhang Spreizung → Ersparnis ist rechnerisch (beides aus denselben Preisen), keine Ursache-Wirkungs-Aussage über den Markt. Er dient nur dazu, Zustände zu bilden.
