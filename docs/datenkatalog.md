# Datenkatalog (K2)

Stand 11.12.2026. Alle Zahlen stammen aus `make all` (Dateien in Klammern). Was hier nicht steht, wird im Modell nicht verwendet.

## 1. Quellen

| Nr. | Quelle | Inhalt | Erhebung / Herkunft | Auflösung, Genauigkeit | Zeitraum | Lizenz / Rechtslage | Datei |
|---|---|---|---|---|---|---|---|
| Q1 | Bundesnetzagentur, SMARD.de, Großhandelspreise Day-Ahead, Gebotszone DE-LU, Filter 4169 | Preis je Stunde in €/MWh | Ergebnis der europäischen Day-Ahead-Auktion (SDAC), keine Messung, sondern ein Marktergebnis | stündlich, 0,01 €/MWh. Seit 01.10.2025 handelt der Day-Ahead-Markt in Viertelstunden, und SMARD bildet für die Stundenauflösung den Mittelwert der Zeitreihe (SMARD-Benutzerhandbuch 04/2026: „je nach gewählter Auflösung Mittelwerte“). | 01.01.2022 bis 31.10.2026, Abruf 07.11.2026 | CC BY 4.0, Namensnennung „Bundesnetzagentur \| SMARD.de“; keine personenbezogenen Daten | `data/raw/*.json` (253 Wochendateien, SHA-256 in `data/raw/manifest.csv`) |
| Q2 | Praxispartner (Molkerei, anonymisiert): Interview 09./10.11.2026; Telefonat mit dem Entscheider 11.12.2026 (Max für das Team) | Interview: Leistung 4 MW, Dauer 2 h, Fenster 22–06 Uhr, heute 22–24 Uhr, Zuschläge, Vertrag (Festpreis nur 06–22 Uhr, nachts Day-Ahead) als Auskunft. Telefonat: Vertragsanteil nachts 100 % und Hygienepuffer 1 h bestätigt | mündliche Auskunft, **nicht gemessen** | Punktwerte | Stand 2026 | Partner anonymisiert, keine Vertragsunterlagen veröffentlicht, keine personenbezogenen Daten | `params.yaml` → `reinigung`, `personal` |
| Q3 | Teamannahmen mit Anker | 3 Personen (Spanne 2–4), 35 €/h (Spanne 30–45; Anker IG-Metall-Entgelttabelle Leiharbeit ab 09/2026, EG 3–5 = 17,11–20,27 €/h brutto), Rufbereitschaft 12,5 % (Analogie § 8 Abs. 3 TVöD, Spanne 0–25 %) | Annahme, begründet | Spannen | – | öffentliche Tariftexte | `params.yaml` → `personal`, `aktionen` |
| Q4 | Gesetzliche Feiertage Bayern (Feiertagsgesetz FTG Bayern, Art. 1) | Feiertagsdaten 2021–2027, Ostertermin nach der Gaußschen Osterformel in der Form von Meeus/Jones/Butcher | Rechenregel | Tag | – | Gesetz | `src/04_aktionen.py` |

## 2. Merkmale und Skalenniveau

| Merkmal | Einheit | Skalenniveau | Quelle | Verwendung | Datei |
|---|---|---|---|---|---|
| Zeitstempel `ts_utc` | Stunde | Intervallskala | Q1 | lückenloses Raster, Zuordnung zur Nacht über das lokale Kalenderdatum | `preise.csv` |
| Preis `preis_eur_mwh` | €/MWh | metrisch, Verhältnisskala mit echtem Nullpunkt; negative Werte heißen: Abnehmer wird vergütet | Q1 | Kosten jedes Blocks | `preise.csv` |
| Startstunde `start_h` | Uhr (lokal) | Intervallskala, zyklisch; im Modell eine Kategorie der Aktion | abgeleitet | Wahl der Aktionen | `naechte.csv` |
| Blockkosten `kosten_eur` | € | Verhältnisskala | Q1 × Q2 | Ergebnismatrix | `naechte.csv` |
| Nachtspreizung `spreizung_eur_mwh` | €/MWh | Verhältnisskala (≥ 0) | abgeleitet (K3) | Zustände | `nacht_merkmale.csv` |
| Zustand `zustand` | niedrig < mittel < hoch | ordinal | abgeleitet | Umweltzustände | `wochen.csv` |
| Zeitraum `periode` | Training, Test, Stresstest | nominal | Festlegung | Holdout | `wochen.csv` |
| Wochentag, Wochenende, Feiertag | – | nominal (binär) | Q4 | Zuschläge, Wochenplan | `src/04_aktionen.py` |
| Leistung, Dauer | MW, h | Verhältnisskala, Konstante | Q2 | Kosten | `params.yaml` |
| Zuschläge, Bereitschaftsanteil | Anteil | Verhältnisskala | Q2, Q3 | Personalkosten | `params.yaml` |
| Ersparnis `ersparnis_eur` | € je Woche | Verhältnisskala | abgeleitet | Matrix, Regeln | `aktionen_wochen.csv` |

## 3. Lücken und Prüfungen (quantifiziert)

| Prüfung | Ergebnis | Beleg |
|---|---|---|
| Rohdateien unverändert | 253 von 253 SHA-256 gleich Manifest | `ergebnisse/datenpruefung.md` |
| Dubletten | 0 | ebd. |
| Stunden außerhalb des Zeitraums | 144 entfernt (Randwochen) | ebd. |
| Fehlende Stunden im UTC-Raster | 0, nichts aufgefüllt | ebd. |
| Werte außerhalb der Auktionsgrenzen −500 bis 5.000 €/MWh | 0; Minimum −500,00, Maximum 936,28; 1.862 Stunden mit negativem Preis, die als echte Marktsignale bleiben | ebd. |
| Nächte | 1.764 von 1.764 Kalendernächten vollständig | `nacht_merkmale.csv` |
| Zeitumstellung | 5 Märznächte mit 7 h (kein „2 Uhr“, 6 statt 7 Blöcke), 5 Oktobernächte mit 9 h (doppeltes „2 Uhr“: das frühere zählt) | `naechte.csv`, Test `test_abschnitt2.py` |
| Wochen | 249 volle Wochen: 104 Training, 94 Test, 51 Stresstest 2022; in der Matrix 198 (Training + Test) | `wochen.csv`, `matrix.md` |

## 4. Mindestbedarf, Genauigkeit, Scheingenauigkeit

Siehe `ergebnisse/datenguete.md`, Teil A, und `ergebnisse/grafiken/05_mindestbedarf.png`.

- **Stichprobe gegen Mindestbedarf:** Wochen sind autokorreliert. Gezählt wird darum die effektive Wochenzahl. Für die Frage „verlegen ja/nein“ reicht sie weit. Für ±10 % Genauigkeit der Ersparnis reicht sie knapp nicht; K7 rechnet darum mit der ausgewiesenen Spanne.
- **Scheingenauigkeit:** Der Unterschied zwischen a1 und a2 liegt weit unter der Unsicherheit. Die Matrix wird darum auf 0,1 T€ gerundet berichtet, und a1 und a2 gelten beim Erwartungswert als gleichwertig.
- **Auflösung Stunde gegen Viertelstunde:** Für ganze Stundenblöcke ist die Rechnung mit Stundenmitteln exakt gleich der Rechnung mit Viertelstundenpreisen: 4 MW × ¼ h × Σ der vier Viertelstundenpreise = 4 MW × 1 h × Stundenmittel. Was die Stundenauflösung nicht zeigt, sind Starts zur Viertelstunde. Unsere Ersparnis ist damit eher zu niedrig als zu hoch (konservativ).

## 5. Aktive Prüfung (Stufe 5): Sensitivität des Ergebnisses zur Datenungenauigkeit

Ein zweiter, unabhängiger Preisdatensatz existiert nicht: SMARD übernimmt die Preise aus derselben Auktion, wie ENTSO-E und die Börse. Wir prüfen darum, ob die Empfehlung bei ungenauen Daten kippt. Die ganze Kette läuft dafür neu mit Preisrauschen, falscher Strommenge, anderer Dauer und fehlenden Nächten. Siehe `ergebnisse/datenguete.md`, Teil B, und `ergebnisse/grafiken/04_robustheit.png`.

Nicht durchgeführt und darum als Grenze benannt (Bericht, Kap. 6.1): eine **Kontrollmessung** mit dem Lastgang oder der Rechnung des Partners gegen die Annahme 4 MW × 2 h. Die Sensitivität oben zeigt, dass die Wahl von halber bis 1,25-facher Strommenge hält.

## 6. Fallstricke

1. Zeitumstellung: Nächte nach Kalenderdatum zuordnen, nicht nach „minus 24 h“ (Fehler gefunden und behoben, Test vorhanden).
2. Marktumstellung auf Viertelstunden am 01.10.2025: Stundenwerte sind seitdem Mittelwerte (siehe 4).
3. Energiekrise 2022: Sie dient nur als Stresstest und nie zum Kalibrieren.
4. Negative Preise sind echte Marktsignale und keine Fehler, darum bleiben sie in den Daten.
5. Die Spannen der Partnerauskunft sind nicht gemessen und darum Teil der Sensitivität.
