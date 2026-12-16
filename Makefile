all:
	cd src && python3 01_daten.py && python3 02_naechte.py && python3 03_zustaende.py && python3 04_aktionen.py && python3 05_matrix.py && python3 06_regeln.py && python3 07_datenguete.py && python3 08_merkmal.py && python3 09_methode.py && python3 10_pruefung.py && python3 11_steuerung.py && python3 12_wochenbericht.py && python3 13_wirtschaftlichkeit.py && python3 14_ziele.py && python3 15_folien.py && python3 16_erklaerung.py && python3 17_sensitivitaet.py && python3 18_wochendifferenzen.py && python3 19_tallage.py && python3 schnittstellen.py
test:
	python3 -m pytest -q tests
