# Steuerung (K7): Kennzahl, Schwellen, Nachsteuern – am Datensatz getestet

## Wer entscheidet was anders als bisher (Vorschlag, mit dem Praxispartner abzustimmen)

| Rolle | bisher | neu |
|---|---|---|
| Werkleitung | Reinigung um 22 Uhr, keine Kennzahl | beschließt Einführung, Pilot und Rücknahme |
| Energieeinkauf | Day-Ahead nachts ohne Bezug zur Reinigung | liest jeden Montag den Wochenbericht, klärt Warnungen, schlägt Nachsteuern vor |
| Schichtleitung Reinigung | plant 22–24 Uhr | plant fest 3–5 Uhr, meldet Abweichungen |
| Betriebsrat | – | stimmt der Verlegung zu (Nachtarbeit, Freitag → Samstagmorgen) |

## Kennzahl und Schwellen

- **Kennzahl:** modellierte Ersparnis je Woche ggü. 22 Uhr (Strom + Personal, Day-Ahead-Preise × 8 MWh), gleitend über 8 Wochen. Sie misst den Markt, nicht die Umsetzung: Ob wirklich um 3 Uhr gereinigt wurde, meldet die Schichtleitung; die tatsächliche Menge misst der Lastgang im Pilot.
- **Warnschwelle:** 695 € je Woche (5-%-Quantil der gleitenden Mittel im Training 2023–24). Folge: Energieeinkauf prüft die Ursache und berichtet der Werkleitung.
- **Rücknahmeschwelle:** 0 € je Woche. Darunter kostet die Verlegung Geld; die Werkleitung entscheidet über die Rückkehr zu 22 Uhr.
- **Nachsteuern:** jedes Quartal beste Stunde der letzten 52 Wochen; Wechsel nur bei mehr als 2.000 € pro Jahr Vorteil.

## Rückwirkender Test der Schwellen

| Zeitraum | Wochen | Warnungen | Rücknahmen |
|---|---|---|---|
| 2023 bis 10/2026 (Training + Test) | 198 | 11 | 0 |
| davon nur Test 2025–10/2026 (Schwelle nicht gesehen) | 94 | 6 | 0 |
| 2022 (Krise) | 34 | 0 | 0 |

Die Rücknahmeschwelle hätte in keinem echten Zeitraum ausgelöst. Warnungen gab es in 11 von 198 Wochen (5,6 %); sie fallen in flache Phasen, in denen die Verlegung wenig bringt, aber nichts kostet. Außerhalb der Stichprobe (nur Testwochen, die die Schwelle nicht gesehen hat) waren es 6 Warnungen und 0 Rücknahmen in 94 Wochen.

### Sensitivität der frei gewählten Parameter (Testwochen und Umkehr-Szenario)

| Fenster (Wochen) | Quantil | Warnschwelle € je Woche | Warnungen im Test | Rücknahmen im Test | Wochen bis Rücknahme bei Umkehr |
|---|---|---|---|---|---|
| 4 | 2,5 % | 518 | 3 | 0 | 2 |
| 4 | 5,0 % | 632 | 6 | 0 | 2 |
| 4 | 10,0 % | 746 | 12 | 0 | 2 |
| 8 | 2,5 % | 630 | 3 | 0 | 6 |
| 8 | 5,0 % | 695 | 6 | 0 | 6 |
| 8 | 10,0 % | 803 | 13 | 0 | 6 |
| 13 | 2,5 % | 697 | 2 | 0 | 9 |
| 13 | 5,0 % | 721 | 5 | 0 | 9 |
| 13 | 10,0 % | 750 | 7 | 0 | 9 |

Keine Kombination löst im Test eine Rücknahme aus (Summe 0). Ein kürzeres Fenster erkennt eine Umkehr schneller (2 statt 9 Wochen); ein höheres Quantil warnt öfter. 8 Wochen und 5 % liegen jeweils in der Mitte und bleiben gesetzt.

## Szenarien ab 2025-01-06: Was, wenn das Nachttal flacher wird oder sich umkehrt?

| Szenario | Faktor Stromvorteil | Wochen bis Warnung | Wochen bis Rücknahme | Ersparnis danach € pro Jahr | Verlust ohne Regel € | Verlust mit Regel € |
|---|---|---|---|---|---|---|
| wie gemessen | 1,0 | 57 | – | 62.984 | 0 | 0 |
| Tal halb so tief | 0,5 | 5 | – | 31.536 | 0 | 0 |
| Tal verschwindet | 0,0 | 3 | 14 | 87 | 630 | 158 |
| Tal kehrt sich um | -0,5 | 2 | 6 | -31.362 | 56.692 | 2.893 |

**Lesart:** „wie gemessen“ zeigt die echten Daten ab 2025 (Warnungen in flachen Phasen, keine Rücknahme). Bei „Tal halb so tief“ warnt die Regel nach 5 Wochen und nimmt nicht zurück. Bei „Tal verschwindet“ warnt die Regel nach 3 Wochen und nimmt nach 14 Wochen zurück. Bei „Tal kehrt sich um“ warnt die Regel nach 2 Wochen und nimmt nach 6 Wochen zurück. Verschwindet die Ersparnis, ist die Rücknahme richtig: Ohne Vorteil gibt es keinen Grund für eine Schicht um 3 Uhr. Kehrt sich das Tal um, begrenzt die Regel den Verlust bis 10/2026 auf 2.893 € statt 56.692 €.

## Nutzen und Aufwand des automatischen Wochenberichts (`src/12_wochenbericht.py`)

| Posten | Annahme (params.yaml) | € |
|---|---|---|
| Einrichtung einmalig | 8 h × 50–80 €/h | 400–640 |
| Lesen pro Jahr | 5 Min. je Woche | 217–347 |
| Alternative: von Hand rechnen pro Jahr | 1,0 h je Woche | 2.600–4.160 |
| Schutz bei umgekehrtem Nachttal (Szenario oben) | gemessen | 53.799 vermiedener Verlust |

Ohne Kennzahl sieht niemand, ob die Verlegung noch spart: Die Stromrechnung trennt die Reinigung nicht von der übrigen Nachtlast (Nachtlast unbekannt, Auskunft Partner). Der Bericht kostet im ersten Jahr höchstens 987 € und spart gegenüber dem Rechnen von Hand mindestens 1.613 €.

## Nachsteuern der festen Uhrzeit (rückwirkend 2025 bis 10/2026)

| Stichtag | aktuelle Stunde | beste Stunde der letzten 52 Wochen | Vorteil € pro Jahr | Wechsel |
|---|---|---|---|---|
| 2025-01-01 | 3 Uhr | 3 Uhr | 0 | nein |
| 2025-04-01 | 3 Uhr | 3 Uhr | 0 | nein |
| 2025-07-01 | 3 Uhr | 3 Uhr | 0 | nein |
| 2025-10-01 | 3 Uhr | 3 Uhr | 0 | nein |
| 2026-01-01 | 3 Uhr | 3 Uhr | 0 | nein |
| 2026-04-01 | 3 Uhr | 2 Uhr | 546 | nein |
| 2026-07-01 | 3 Uhr | 2 Uhr | 123 | nein |
| 2026-10-01 | 3 Uhr | 3 Uhr | 0 | nein |

In 8 Quartalsprüfungen gab es keinen Wechsel. Die Regel hält 3 Uhr, solange keine andere Stunde klar besser ist.
