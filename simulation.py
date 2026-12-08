"""Simuliert die Bearbeitung der Beispieltickets, damit die KPIs Daten haben.

Die Werte sind erfunden, aber plausibel: Die meisten Tickets halten das SLA ein, einige nicht.
Der Zufallsgenerator wird übergeben. Mit demselben Startwert (Seed) entstehen immer dieselben
Werte, so sind Präsentation, Tests und Demo reproduzierbar.
"""
import random

ANTEIL_OHNE_BEWERTUNG = 0.3  # Nicht alle Kund:innen beantworten die Umfrage nach dem Abschluss.
FCR_WAHRSCHEINLICHKEIT_1ST_LEVEL = 0.8


def simuliere_bearbeitung(level: int, sla_prioritaet: dict, zufall: random.Random) -> dict:
    """Return Reaktions- und Lösungszeit in Servicezeit-Minuten, Erstlösung und Bewertung (1–5 oder None)."""
    reaktion_min = round(sla_prioritaet["reaktion_min"] * zufall.uniform(0.2, 1.15))

    # Der 1st Level löst schnell, höhere Level brauchen länger. Bis zu 10 % über der Frist = SLA verletzt.
    untergrenze = 0.1 if level == 1 else 0.35
    loesung_min = round(sla_prioritaet["loesung_min"] * zufall.uniform(untergrenze, 1.1))
    loesung_min = max(loesung_min, reaktion_min)

    erstkontakt_geloest = level == 1 and zufall.random() < FCR_WAHRSCHEINLICHKEIT_1ST_LEVEL

    if zufall.random() < ANTEIL_OHNE_BEWERTUNG:
        bewertung = None
    else:
        bewertung = 5 if erstkontakt_geloest else 4
        if loesung_min > sla_prioritaet["loesung_min"]:
            bewertung -= 2
        bewertung += zufall.choice([-1, 0, 0, 1])
        bewertung = min(5, max(1, bewertung))

    return {
        "reaktion_min": reaktion_min,
        "loesung_min": loesung_min,
        "erstkontakt_geloest": erstkontakt_geloest,
        "bewertung": bewertung,
    }
