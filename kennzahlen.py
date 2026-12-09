"""Berechnet die drei SLA-KPIs und die Auswertungen für die Präsentation.

KPI 1 – SLA-Einhaltungsquote: Anteil der Tickets, deren Reaktion UND Lösung in der Frist lagen.
KPI 2 – First Contact Resolution (FCR): Anteil der Tickets, die beim ersten Kontakt gelöst wurden.
KPI 3 – Kundenzufriedenheit (CSAT): Anteil der Bewertungen mit 4 oder 5 von 5 Punkten.

Alle Funktionen rechnen nur mit Listen von dicts (keine Datenbank, keine Ausgabe) und sind
dadurch einfach zu testen.
"""


def quote(teil: int, gesamt: int) -> float | None:
    """Return den Anteil in Prozent mit einer Nachkommastelle, oder None, wenn es keine Daten gibt."""
    if gesamt == 0:
        return None
    return round(100 * teil / gesamt, 1)


def abgeschlossene(tickets: list[dict]) -> list[dict]:
    """Return nur die Tickets, für die Bearbeitungszeiten vorliegen."""
    return [ticket for ticket in tickets if ticket["loesung_min"] is not None]


def sla_eingehalten(ticket: dict, sla_prioritaet: dict) -> bool:
    """Return True, wenn Reaktions- und Lösungszeit innerhalb der Fristen der Priorität liegen."""
    return (
        ticket["reaktion_min"] <= sla_prioritaet["reaktion_min"]
        and ticket["loesung_min"] <= sla_prioritaet["loesung_min"]
    )


def sla_einhaltung(tickets: list[dict], prioritaeten: list[dict]) -> dict:
    """Return die SLA-Einhaltungsquote gesamt und je Priorität (KPI 1)."""
    fertig = abgeschlossene(tickets)
    je_prioritaet = []
    eingehalten_gesamt = 0

    for prioritaet in prioritaeten:
        betroffen = [ticket for ticket in fertig if ticket["prioritaet"] == prioritaet["id"]]
        eingehalten = sum(1 for ticket in betroffen if sla_eingehalten(ticket, prioritaet))
        eingehalten_gesamt += eingehalten
        je_prioritaet.append({
            "prioritaet": prioritaet["id"],
            "name": prioritaet["name"],
            "anzahl": len(betroffen),
            "eingehalten": eingehalten,
            "quote": quote(eingehalten, len(betroffen)),
        })

    return {"quote": quote(eingehalten_gesamt, len(fertig)), "je_prioritaet": je_prioritaet}


def fcr_quote(tickets: list[dict]) -> dict:
    """Return den Anteil der beim Erstkontakt gelösten Tickets (KPI 2)."""
    fertig = abgeschlossene(tickets)
    geloest = sum(1 for ticket in fertig if ticket["erstkontakt_geloest"])
    return {"quote": quote(geloest, len(fertig)), "geloest": geloest, "anzahl": len(fertig)}


def csat_quote(tickets: list[dict]) -> dict:
    """Return den Anteil positiver Bewertungen (4 oder 5) an allen abgegebenen Bewertungen (KPI 3)."""
    bewertungen = [ticket["bewertung"] for ticket in tickets if ticket["bewertung"] is not None]
    positiv = sum(1 for bewertung in bewertungen if bewertung >= 4)
    verteilung_punkte = {punkte: bewertungen.count(punkte) for punkte in range(1, 6)}
    return {
        "quote": quote(positiv, len(bewertungen)),
        "positiv": positiv,
        "anzahl": len(bewertungen),
        "verteilung": verteilung_punkte,
    }


def verteilung(tickets: list[dict], feld: str) -> dict:
    """Return, wie oft jeder Wert des Feldes vorkommt, z. B. Tickets je Level."""
    zaehler = {}
    for ticket in tickets:
        wert = ticket[feld]
        zaehler[wert] = zaehler.get(wert, 0) + 1
    return dict(sorted(zaehler.items(), key=lambda eintrag: str(eintrag[0])))


def trefferquote(klassifizierungen: list[dict], tickets: list[dict]) -> list[dict]:
    """Return je Quelle, wie oft Kategorie, Level und Priorität mit der Soll-Zuordnung übereinstimmen."""
    soll = {ticket["id"]: ticket for ticket in tickets}
    ergebnisse = []

    for quelle in sorted({eintrag["quelle"] for eintrag in klassifizierungen}):
        eintraege = [eintrag for eintrag in klassifizierungen
                     if eintrag["quelle"] == quelle and eintrag["ticket_id"] in soll]
        ergebnis = {"quelle": quelle, "anzahl": len(eintraege)}
        for feld in ("kategorie", "level", "prioritaet"):
            richtig = sum(1 for eintrag in eintraege if eintrag[feld] == soll[eintrag["ticket_id"]][feld])
            ergebnis[feld] = quote(richtig, len(eintraege))
        ergebnisse.append(ergebnis)

    return ergebnisse


def erstelle_bericht(tickets: list[dict], klassifizierungen: list[dict], sla: dict) -> dict:
    """Return alle Kennzahlen und Auswertungen für die Präsentation in einem dict."""
    fertig = abgeschlossene(tickets)
    return {
        "anzahl_tickets": len(fertig),
        "ziele": sla["ziele"],
        "sla_einhaltung": sla_einhaltung(fertig, sla["prioritaeten"]),
        "fcr": fcr_quote(fertig),
        "csat": csat_quote(fertig),
        "je_level": verteilung(fertig, "level"),
        "je_kategorie": verteilung(fertig, "kategorie"),
        "je_quelle": verteilung(fertig, "quelle"),
        "je_typ": verteilung(fertig, "typ"),
        "changes": sum(1 for ticket in fertig if ticket["change_erforderlich"]),
        "trefferquote": trefferquote(klassifizierungen, fertig),
    }
