# Tal-Lage und Schnittstelle zum Zielsystem (Schritt 19, R3)

## A. Eigenes Merkmal Tal-Lage

Tal-Lage = Anteil der Nächte einer Woche, in denen 3 Uhr der günstigste Start ist (Mittel 37 %, 198 Wochen). Zielgröße: a1 − a2 in € je Woche.

| Merkmal | R² Training | R² Testwochen (ungesehen) |
|---|---|---|
| Preisregime (Max, Schritt 3) | 0,044 | 0,040 |
| Tal-Lage (Schritt 19) | 0,047 | 0,140 |

Vorsprung der Tal-Lage im Test (Block-Bootstrap, 2.000 Stichproben, Blocklänge 4): 0,018 bis 0,190 (95 %), größer 0 in 99,2 %. Im Training sind beide gleich gut; der Vorsprung zeigt sich erst in den ungesehenen Wochen.

| Tal bei 3 Uhr | Wochen | a1 − a2 € je Woche |
|---|---|---|
| selten (höchstens 3 von 7 Nächten) | 144 | -3,2 |
| oft (mindestens 4 von 7 Nächten) | 54 | 19,7 |

Gegenprobe (negativ, offen berichtet): Aus der Vorwoche ist die Tal-Lage kaum vorhersagbar (r = 0,19), mit a1 − a2 hängt sie dann gar nicht mehr zusammen (r = 0,07). Die Wochenplanung kann deshalb nicht wissen, wo das Tal der nächsten Woche liegt: Das erklärt, warum sie keinen gesicherten Vorteil hat, und stützt fest 3 Uhr.

## B. Schnittstelle Matrix → Zielsystem (R4)

Statt des Erwartungswerts wird jede der 2.000 Bootstrap-Stichproben der Matrix als Kriterium Ersparnis in Caros AHP und Scoring eingesetzt. Fest 3 Uhr gewinnt im AHP in 100,0 %, im Scoring in 100,0 % der Stichproben; kleinster Abstand zum Zweiten 0,160 (Basis 0,800 gegen 0,635). Die Empfehlung des Zielsystems hängt nicht an der Unsicherheit der Matrix.
