# Wochendifferenzen vor dem Test (Schritt 18, R3)
198 Wochen (Training und Test), Krise 2022 nicht enthalten. 95-%-Grenze der Autokorrelation ±0,14. Faustregel Blocklänge n^(1/3) = 5,8 Wochen. Seed 42, 2000 Stichproben.

## a1_minus_a0: fest gegen 22 Uhr
- Verteilung (€ pro Woche): Min 199, 5 % 464, Median 1.085, 95 % 2.187, Max 4.603; Mittel 1.185,6, Schiefe 1,44.
- training: 104 Wochen, Mittel 1.162,4 € pro Woche (× 52 = 60.443 € pro Jahr).
- test: 94 Wochen, Mittel 1.211,2 € pro Woche (× 52 = 62.984 € pro Jahr).
- Auffällige Wochen (|mod. z| > 3,5): 1 – 2026-06-22 (test, hoch, 4.603 €). Sie bleiben drin: echte Marktwochen, keine Datenfehler (Schritt 1 prüft Lücken und Grenzen).
- Autokorrelation Lag 1–8: 0,49, 0,44, 0,38, 0,23, 0,24, 0,18, 0,10, 0,14. Signifikant bis Lag 6.

| Blocklänge | 95-%-Intervall Wochenmittel (€) | Anteil > 0 |
|---|---|---|
| 1 | 1.105,5 bis 1.264,9 | 100,0 % |
| 2 | 1.086,6 bis 1.277,6 | 100,0 % |
| 4 | 1.055,4 bis 1.302,9 | 100,0 % |
| 6 | 1.047,8 bis 1.315,7 | 100,0 % |
| 8 | 1.020,3 bis 1.327,8 | 100,0 % |

## a1_minus_a2: fest gegen wöchentlich
- Verteilung (€ pro Woche): Min -184, 5 % -82, Median 2, 95 % 76, Max 239; Mittel 3,1, Schiefe 0,41.
- training: 104 Wochen, Mittel 14,2 € pro Woche (× 52 = 741 € pro Jahr).
- test: 94 Wochen, Mittel -9,3 € pro Woche (× 52 = -483 € pro Jahr).
- Auffällige Wochen (|mod. z| > 3,5): 5 – 2023-01-02 (training, hoch, 239 €); 2023-10-02 (training, hoch, 145 €); 2024-07-15 (training, hoch, 142 €); 2025-09-01 (test, mittel, -184 €); 2025-10-20 (test, hoch, 126 €). Sie bleiben drin: echte Marktwochen, keine Datenfehler (Schritt 1 prüft Lücken und Grenzen).
- Autokorrelation Lag 1–8: 0,04, 0,07, 0,02, 0,06, 0,07, -0,03, -0,03, -0,02. Signifikant bis Lag 0.

| Blocklänge | 95-%-Intervall Wochenmittel (€) | Anteil > 0 |
|---|---|---|
| 1 | -3,8 bis 9,8 | 83,0 % |
| 2 | -4,0 bis 9,1 | 77,5 % |
| 4 | -5,0 bis 8,7 | 73,7 % |
| 6 | -5,2 bis 8,7 | 70,2 % |
| 8 | -5,3 bis 8,5 | 69,5 % |

## Folgerung

- Ersparnis (a1 − a0): Wochen hängen bis etwa 6 Wochen zusammen (ρ₁ ≈ 0,5). Blocklänge 4 liegt am unteren Rand der Faustregel; mit 6 oder 8 Wochen wird das Intervall nur wenig breiter. Die Aussage „Verlegen spart sicher“ hängt nicht an der Blocklänge.
- Fest gegen wöchentlich (a1 − a2): keine Abhängigkeit zwischen den Wochen; das Vorzeichen wechselt zwischen Training und Test (In-Sample-Effekt der im Training gewählten Uhrzeit, Schritt 9 C). a1 und a2 bleiben nicht trennbar.
