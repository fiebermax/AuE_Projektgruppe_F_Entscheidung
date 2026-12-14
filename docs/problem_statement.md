# Problem Statement (K1) – Verantwortung R1 Chiara

Verantwortlich: R1 Chiara Schamper (Projektleitung); erarbeitet in den gemeinsamen Teamsitzungen.

| Element | Festlegung | Begründung / Beleg |
|---|---|---|
| Leitfrage | Welche Reinigungsstrategie soll das Werk ab 2027 einführen, damit die erwartete Nettoersparnis möglichst hoch ist, die Hygienefreigabe gesichert bleibt und die Personalbelastung vertretbar ist? | Teamfestlegung R1 aus dem Interview mit dem Praxispartner (Datenkatalog Q2), vom Entscheider im Telefonat 11.12.2026 bestätigt |
| Entscheider | Werksleitung mit zentralem Einkauf; der Betriebsrat muss der Nachtarbeit 3–5 Uhr zustimmen | Telefonat mit dem Entscheider beim Praxispartner, 11.12.2026 (Projekttagebuch); Zustimmung des Betriebsrats nach BetrVG |
| Entscheidung 1 (Gegenstand dieses Projekts) | Einführung von 3 Uhr über einen Pilot von 8 Wochen: Werksleitung mit Einkauf, Beschluss vor dem Pilotstart am 04.01.2027 | Pilotstart als Teamvorschlag in params.yaml (steuerung.einfuehrung); bis dahin müssen Betriebsrat und Schichtplan stehen (wirtschaftlichkeit.md A) |
| Entscheidung 2 (nach dem Pilot) | Übernahme in den Regelbetrieb, Rückfallebene 2 Uhr oder Rückkehr zu 22 Uhr: Werksleitung nach festen Kriterien, in der Woche ab dem 01.03.2027 (Vorschlag) | Pilot 04.01.–28.02.2027; Kriterien Go / Anpassen / No-Go / Abbruch in Bericht Abschnitt 5.2 |
| Prozess heute | Reinigung 4 MW × 2 h, Start 22 Uhr, Ende 24 Uhr; Produktionsstart 06 Uhr | params.yaml (reinigung) |
| Erfolgsmaß | Erwartete Nettoersparnis in € pro Jahr gegenüber 22 Uhr, nach Personalkosten | Die Strommenge bleibt gleich (8 MWh je Nacht), scheidet also aus. Der Preis je MWh übersieht Nacht- und Wochenendzuschläge. Nur die Nettoersparnis in € vergleicht Strom und Personal in einer Einheit. |
| Nebenbedingung Hygiene | Reinigung endet mindestens 1 h vor Produktionsstart, Hygieneprobe unter dem Grenzwert | Hygiene, vom Praxispartner am 11.12.2026 bestätigt; als Mindestanforderung, nicht als gewichtetes Ziel (ergebnisse/ziele.md B) |
| Nebenbedingung Schichtbesetzung | Jede Reinigungsnacht ist mit 3 Personen besetzt, der Betriebsrat stimmt zu | params.yaml (personal.personen); im Pilot als Go-Kriterium geprüft (Bericht Abschnitt 5.2) |
| Eigenes Ziel Personal | Nachtbelastung so gering wie möglich (gewichtet im AHP) | ergebnisse/ziele.md C |
| Nullhypothese H₀ | Keine Alternative spart im ersten Jahr nach Abzug von Personal- und Umstellungskosten mehr als das Unterlassen (a0) | Dass 3 Uhr Strom spart, zeigte schon das Analyseprojekt; geprüft wird darum die Ersparnis nach allen Kosten. Verworfen: ergebnisse/methode.md A (Block-Bootstrap) |
| Alternativen | a0 22 Uhr (Unterlassen, Basis) · a1 fest 3 Uhr · a2 wöchentlich · a3 täglich mit Rufbereitschaft | ergebnisse/matrix.md |
| Vertrag | Nachts 100 % Day-Ahead, Festpreis nur 06–22 Uhr | vom Entscheider bestätigt, 11.12.2026; der Vertragsfall mit 30 % Spot ist als zweiter Umweltzustand gerechnet und ändert die Wahl nicht (ergebnisse/matrix.md) |
| Nichtziele | Netzentgelte, andere Lasten, Neuverhandlung des Gesamtvertrags, Prognose einzelner Nachtpreise | Teamfestlegung zur Abgrenzung des Auftrags; Preisprognose mit Daten verworfen (methode.md D) |
| Annahmen mit Spanne | Leistung 4 MW (Auskunft, 3–5 MW geprüft), 3 Personen, 35 €/h (30–45), Zuschläge laut Partner, Tiefnachtzulage nicht enthalten | params.yaml (jede Zeile kommentiert), pruefung.md C |
| Prüfung, ob die Daten die Frage tragen | 42.360 Stunden ohne Lücken; Ergebnis gegen Datenungenauigkeit getestet | ergebnisse/datenguete.md |
| Vorarbeit aus dem Analyseprojekt | SMARD-Daten 2022–10/2026, ihre Bereinigung und der Backtest von fester und wöchentlicher Startzeit gegen 22 Uhr | stammen aus der ersten Abgabe (Repository AuE_Flexibilitaetswert_DayAhead, Stand 15.11.2026); hier neu gerechnet, aber als Vorarbeit gekennzeichnet (Bericht Abschnitt 1.3) |
