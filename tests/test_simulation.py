import random

from simulation import simuliere_bearbeitung

P3 = {"id": "P3", "name": "Normale Störung", "reaktion_min": 240, "loesung_min": 1620}


def test_simulation_ist_mit_demselben_seed_reproduzierbar():
    erstes = simuliere_bearbeitung(1, P3, random.Random(42))
    zweites = simuliere_bearbeitung(1, P3, random.Random(42))
    assert erstes == zweites


def test_simulation_liefert_plausible_werte():
    zufall = random.Random(1)
    for _ in range(200):
        ergebnis = simuliere_bearbeitung(2, P3, zufall)
        assert 0 <= ergebnis["reaktion_min"] <= ergebnis["loesung_min"]
        assert ergebnis["loesung_min"] <= P3["loesung_min"] * 1.1
        assert ergebnis["bewertung"] is None or 1 <= ergebnis["bewertung"] <= 5


def test_nur_der_1st_level_loest_beim_erstkontakt():
    zufall = random.Random(7)
    ergebnisse = [simuliere_bearbeitung(level, P3, zufall) for level in (2, 3) for _ in range(50)]
    assert not any(ergebnis["erstkontakt_geloest"] for ergebnis in ergebnisse)
