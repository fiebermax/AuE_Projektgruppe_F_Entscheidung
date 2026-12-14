# Wirtschaftlichkeit, Variante, Pilot, FMEA (K7)

## A. Lohnt die Einführung von a1 (3 Uhr)?

10.000 Ziehungen: Ersparnis aus dem Monte-Carlo (Schritt 10), Einmalaufwand je Ziehung aus den Spannen in `params.yaml` → `umstellung` (Seed 42).

| Größe | Median | 5-%-Quantil | 95-%-Quantil |
|---|---|---|---|
| Ersparnis € pro Jahr | 61.598 | 47.771 | 75.509 |
| Einmalaufwand € | 7.610 | 4.688 | 10.508 |
| davon Betriebsrat € | 1.787 | 1.056 | 2.729 |
| davon Schichtplan € | 766 | 501 | 1.106 |
| davon Hygienevalidierung € | 5.034 | 2.304 | 7.708 |
| Amortisation in Wochen | 6,4 | 4,0 | 9,4 |
| Summe über 3 Jahre € | 177.134 | 136.345 | 218.152 |

Die Umstellung hat sich in 80,1 % der Ziehungen nach spätestens 8 Wochen bezahlt gemacht, in 100,0 % nach einem halben Jahr. Kipppunkt: Erst ein Einmalaufwand über 47.771 € (ein Jahr Ersparnis im ungünstigen 5-%-Fall) würde die Amortisation über ein Jahr schieben.

## B. a1 oder a2? Der Aufwand entscheidet

a2 lag im Test um 483 € pro Jahr vorn (statistisch nicht gesichert, Schritt 9). Die Wochenplanung kostet aber 0,5–1,0 h je Woche, also 1.300–4.160 € pro Jahr, dazu jede Woche andere Schichtzeiten. Netto liegt a2 damit bei -3.677 bis -817 € pro Jahr gegenüber a1. **a1 ist in jeder Kombination vorn.** Empfehlung: feste Uhrzeit 3 Uhr.

## C. Pilot als zweistufige Entscheidung

Annahmen (`params.yaml` → `pilot`): Problemwahrscheinlichkeit q = 0,15, ungeplanter Rückbau R = 15.000 €, Mehraufwand Pilot P = 2.000 €, Pilot 8 Wochen, ohne Pilot fällt ein Problem nach 8 Wochen auf. Ersparnis N = 61.650 € pro Jahr (Bayes), Horizont 3 Jahre, Betriebsratsanteil des Einmalaufwands E_BR = 1.820 € (fällt mit Pilot nur bei Erfolg an), übriger Einmalaufwand E_P = 5.780 €.

| Option | Erwartungswert € über den Horizont |
|---|---|
| A direkt einführen | 148.780 |
| B 8 Wochen Pilot, dann entscheiden | 149.303 |
| C nicht einführen | 0 |

Herleitung: EW(A) = −E + (1−q)·N·H + q·(N·d/52 − R); EW(B) = −P − E_P + N·w/52 + (1−q)·(N·(H − w/52) − E_BR). Mit w = d folgt EW(B) − EW(A) = q·(R + E_BR) − P.

**Abgrenzung der Drei-Jahres-Zahlen:** Die Summe über 3 Jahre in Abschnitt A (Median 177.134 €, 5–95 % 136.345–218.152 €) ist die Monte-Carlo-Verteilung ohne Betriebsrisiko (3–5 Uhr trägt immer). Der Erwartungswert hier (148.780 € direkt, 149.303 € mit Pilot) rechnet mit fester Ersparnis N und einem Problemrisiko q = 0,15; er liegt deshalb niedriger.

**Kipppunkt:** Der Pilot lohnt, sobald q > q* = P / (R + E_BR) = 0,119. Über die Spannen (q 0,05–0,30, R 5–30 T€, P 1–4 T€; 27 Kombinationen) ist der Pilot in 15 Kombinationen besser, also etwa so oft wie nicht. Im Erwartungswert liegen A und B fast gleich (523 € Unterschied), beide weit über C. **Den Ausschlag gibt der schlechteste Fall:** Trägt 3–5 Uhr betrieblich nicht, endet A bei -13.115 €, B bei 1.705 € (Maximin wählt B). Empfehlung: Pilot, weil er schon spart und das betriebliche Risiko (Hygiene, Team, FMEA Rang 1–3) misst, bevor die Betriebsvereinbarung fest ist.

## D. FMEA (Teamurteil mit Angaben des Praxispartners, im Pilot an echten Nächten überprüft)

| Rang | Fehlerart | Folge | B | A | E | RPZ | Beleg für A | Maßnahme |
|---|---|---|---|---|---|---|---|---|
| 1 | Team lehnt Samstagmorgen ab (Freitagnacht) | Krankmeldungen, Fluktuation | 5 | 5 | 3 | 75 | Daten: Freitag 14,6 % Verlustnächte, Team arbeitet Samstag | Betriebsrat früh einbinden; Freitag ggf. 22 Uhr lassen |
| 2 | Reinigung 3–5 Uhr nicht rechtzeitig fertig | Produktionsstart 06 Uhr verzögert | 8 | 3 | 3 | 72 | Team: 1 h Puffer bis 06 Uhr | Laufzeiten im Pilot messen; Start 2 Uhr als Rückfallebene |
| 3 | Hygieneergebnis nachts schlechter | Freigabe verweigert, Produkt gesperrt | 10 | 2 | 3 | 60 | Team: gleiches Verfahren, nur andere Uhrzeit | ATP-/Abklatschproben jede Pilotwoche |
| 4 | Vertrag: Festpreis künftig auch nachts | Ersparnis entfällt | 7 | 2 | 2 | 28 | Partner: heute 100 % Day-Ahead nachts | Vertragsprüfung bei jeder Verlängerung |
| 5 | Nachttal flacher oder umgekehrt | Ersparnis sinkt oder wird negativ | 6 | 2 | 2 | 24 | Daten: kein belegter Trend (Schritt 10) | Wochenbericht mit Warn- und Rücknahmeschwelle (Schritt 11) |
| 6 | Datenabruf SMARD fällt aus | Kennzahl fehlt eine Woche | 3 | 3 | 1 | 9 | Team | Skript bricht mit Meldung ab; Woche nachholen |
| 7 | Zeitumstellung bringt Plan durcheinander | Reinigung zur falschen Stunde | 4 | 1 | 2 | 8 | Daten: 3 Uhr existiert in jeder Nacht (Test) | fester Start 3 Uhr ist umstellungssicher |

Skala je 1 (gering) bis 10 (hoch); bei E bedeutet 10 „kaum zu entdecken“. Freitag bei 22 Uhr zu lassen kostet laut Daten 112 € je Freitagnacht, etwa 5,8 T€ pro Jahr.
