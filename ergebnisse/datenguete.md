# Datengüte (K2): Mindestbedarf und Sensitivität des Ergebnisses zur Datenungenauigkeit

## A. Reicht die Datenmenge?

Wochen sind nicht unabhängig (Preisphasen dauern mehrere Wochen). Gezählt wird darum die effektive Wochenzahl n_eff = n·(1−ρ)/(1+ρ).

| Größe | Ziel | Wochen n | ρ | n_eff | Mittel € je Woche | 95-%-Unsicherheit ± € je Woche | nötig n_eff | reicht? |
|---|---|---|---|---|---|---|---|---|
| Ersparnis a1 ggü. a0 je Woche | von 0 unterscheidbar | 198 | 0,49 | 67 | 1.186 | 139 | 2 | ja |
| Ersparnis a1 ggü. a0 je Woche | ±10 % genau | 198 | 0,49 | 67 | 1.186 | 139 | 92 | **nein** |
| Unterschied a2 − a1 je Woche | von 0 unterscheidbar | 198 | 0,04 | 182 | -3 | 7 | 1.875 | **nein** |

Genauigkeit der Matrixzellen von a1 (Kern der Empfehlung), € pro Jahr:

| Zustand | Wochen | n_eff | Mittel | 95-%-Unsicherheit ± | nötig n_eff für ±10 % | reicht? |
|---|---|---|---|---|---|---|
| niedrig | 68 | 49 | 33.418 | 2.463 | 27 | ja |
| mittel | 60 | 60 | 56.126 | 1.905 | 7 | ja |
| hoch | 70 | 42 | 93.809 | 7.523 | 27 | ja |

Mindestbedarf je Zelle (R3): so viele effektive Wochen, dass jede Zelle von a1 auf ±10 % ihres Mittels genau ist. Nötig sind höchstens 27 effektive Wochen, vorhanden mindestens 42.

**Lesart:** Für „verlegen ja/nein“ reichen die Daten deutlich (67 effektive Wochen, nötig 2). Für die Wirtschaftlichkeit ist die Ersparnis auf ± 11,7 % genau (Ziel ±10 % bräuchte 92 effektive Wochen; Normalnäherung mit effektiver Stichprobe); die Wirtschaftlichkeit (K7) rechnet darum mit Spannen statt Punktwerten. Der Unterschied a2 − a1 (-3 € je Woche, ± 7) ist mit diesen Daten **nicht** von 0 zu unterscheiden; dafür bräuchte es rund 1.875 effektive Wochen. Die Matrix wird darum in Folien und Grafiken auf 0,1 T€ gerundet gezeigt (die Tabellen behalten ganze Euro nur zum Nachrechnen), und a1 und a2 gelten beim Erwartungswert als gleichwertig (keine Scheingenauigkeit). Zwischen ihnen entscheiden Risiko, Aufwand und weitere Ziele.

## B. Kippt die Empfehlung bei ungenauen Daten?

Kernaussage geprüft: *a1 oder a2 ist nach Bayes am besten, beide sparen ggü. a0, a3 liegt dahinter.* Jedes Szenario rechnet die ganze Kette 02 → 06 neu (Zustandsgrenzen, feste Uhrzeit, Wochenplan, Matrix, Regeln). Zufallsszenarien: 40 Wiederholungen, Seed 42.

| Gruppe | Szenario | Läufe | Kern hält | a1 vor a2 | Bayes a1 T€/a | Bayes a2 T€/a | Bayes a3 T€/a | a1 schlechtester Lauf T€/a | feste Uhrzeit | Wochen |
|---|---|---|---|---|---|---|---|---|---|---|
| Basis | Basis (Daten wie geliefert) | 1 | 100 % | 100 % | 61,6 | 61,5 | 27,8 | 61,6 | 3 Uhr | 198 |
| Preisrauschen | σ = 2 €/MWh | 40 | 100 % | 98 % | 61,6 | 61,4 | 28,9 | 61,3 | 3 Uhr | 198 |
| Preisrauschen | σ = 5 €/MWh | 40 | 100 % | 100 % | 61,6 | 61,2 | 32,7 | 61,0 | 3 Uhr | 198 |
| Preisrauschen | σ = 10 €/MWh | 40 | 100 % | 100 % | 61,8 | 60,8 | 41,4 | 60,3 | 3 Uhr | 198 |
| Preisrauschen | σ = 15 €/MWh | 40 | 100 % | 100 % | 61,3 | 60,0 | 51,3 | 59,6 | 3 Uhr | 198 |
| Preisrauschen | σ = 20 €/MWh | 40 | 15 % | 98 % | 61,0 | 58,3 | 61,8 | 56,7 | 2/3 Uhr | 198 |
| Strommenge | Strommenge × 0,50 | 1 | 100 % | 100 % | 30,8 | 30,8 | -5,2 | 30,8 | 3 Uhr | 198 |
| Strommenge | Strommenge × 0,75 | 1 | 100 % | 100 % | 46,2 | 46,1 | 11,3 | 46,2 | 3 Uhr | 198 |
| Strommenge | Strommenge × 1,25 | 1 | 100 % | 100 % | 77,1 | 76,8 | 44,3 | 77,1 | 3 Uhr | 198 |
| Reinigungsdauer | Dauer 1 h statt 2 h | 1 | 100 % | 100 % | 40,6 | 40,4 | 5,4 | 40,6 | 3 Uhr | 198 |
| Reinigungsdauer | Dauer 3 h statt 2 h | 1 | 100 % | 0 % | 74,4 | 74,9 | 40,9 | 74,4 | 2 Uhr | 198 |
| Fehlende Nächte | 10 % der Nächte fehlen | 40 | 100 % | 85 % | 61,5 | 61,3 | 27,7 | 58,1 | 3 Uhr | 95 |
| Fehlende Nächte | 25 % der Nächte fehlen | 40 | 100 % | 60 % | 60,1 | 60,0 | 27,2 | 51,2 | 3 Uhr | 26 |

Warum diese Störungen: Day-Ahead-Preise sind Auktionsergebnisse ohne Messfehler; ungenau sind (1) die Stundenwerte seit 01.10.2025, die SMARD aus Viertelstundenpreisen mittelt, (2) die Auskunft 4 MW und 100 % Spot (nicht gemessen), (3) die Reinigungsdauer, (4) Datenlücken bei künftigen Abrufen. Das Preisrauschen bis σ = 20 €/MWh je Stunde ist ein bewusst grober Test: Die mittlere Wochenspreizung, also das ganze Sparpotenzial, liegt in derselben Größenordnung.

**Kippbedingung Datenfehler:** Die Kernaussage hält in allen Läufen bis σ = 15 €/MWh und kippt erstmals bei σ = 20 €/MWh (hält dort in 15 % der Läufe). Sie kippt nicht, weil a1 oder a2 schlechter würden, sondern weil a3 scheinbar besser wird: Die Tagesplanung wählt jede Nacht den günstigsten Block und greift damit gezielt die zufällig nach unten verrauschten Stunden ab (Auswahlverzerrung). Grobes Rauschen erzeugt also Scheinflexibilität. SMARD liefert Preise auf 0,01 €/MWh genau, und für ganze Stundenblöcke ist das Stundenmittel der Viertelstundenpreise exakt dieselbe Energierechnung (4 MW × ¼ h × Σ Viertelstundenpreise = 4 MW × 1 h × Σ Stundenmittel). Ein Fehler dieser Größe ist in den Daten darum nicht plausibel.

Fehlende Nächte: Eine Woche zählt nur vollständig. Bei 25 % fehlenden Nächten bleiben im Median nur 26 auswertbare Wochen, und die Kernaussage hält trotzdem in jedem Lauf. Das stützt Teil A: Für „verlegen ja/nein“ reichen schon wenige Dutzend Wochen.

Basis zur Kontrolle (muss der Matrix aus Schritt 5 entsprechen): Bayes a1 61.650 €, a2 61.490 €, a3 27.831 € pro Jahr.
