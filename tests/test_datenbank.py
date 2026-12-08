import pytest

from datenbank import (
    STATUS_AN_FACHTEAM,
    STATUS_BEANTWORTET,
    STATUS_IN_PRUEFUNG,
    STATUS_NEU,
    entscheide_vorschlag,
    erfasse_ticket,
    ist_leer,
    lade_offene_vorschlaege,
    lade_ticket,
    lade_tickets,
    setze_zurueck,
    speichere_abgeschlossenes_ticket,
    speichere_vorschlag,
    verbinde,
)

VORSCHLAG = {"kategorie": "drucker", "level": 1, "prioritaet": "P3", "artikel_id": "KB-005",
             "eskalation": False, "antwortentwurf": "Bitte prüfen Sie den Drucker."}


@pytest.fixture
def verbindung():
    """Return eine leere Datenbank im Arbeitsspeicher, die nach dem Test verschwindet."""
    verbindung = verbinde(":memory:")
    setze_zurueck(verbindung)
    yield verbindung
    verbindung.close()


def test_neue_datenbank_ist_leer():
    assert ist_leer(verbinde(":memory:")) is True


def test_abgeschlossenes_ticket_wird_mit_soll_zuordnung_gespeichert(verbindung):
    ticket = {"id": "T-001", "quelle": "E-Mail", "eingang": "04.06. 09:15", "absender": "Jens Müller",
              "betreff": "Password", "text": "...", "soll": {"kategorie": "konto", "level": 1,
              "prioritaet": "P3", "typ": "Service Request", "change_erforderlich": False}}
    ergebnis = {"reaktion_min": 30, "loesung_min": 60, "erstkontakt_geloest": True, "bewertung": 5}

    speichere_abgeschlossenes_ticket(verbindung, ticket, ergebnis)

    gespeichert = lade_ticket(verbindung, "T-001")
    assert gespeichert["kategorie"] == "konto"
    assert gespeichert["loesung_min"] == 60
    assert ist_leer(verbindung) is False


def test_erfasste_tickets_bekommen_fortlaufende_ids_und_status_neu(verbindung):
    erste = erfasse_ticket(verbindung, "E-Mail", "A", "Drucker", "Geht nicht", "heute")
    zweite = erfasse_ticket(verbindung, "Portal", "B", "VPN", "Geht nicht", "heute")

    assert (erste, zweite) == ("N-001", "N-002")
    assert [ticket["status"] for ticket in lade_tickets(verbindung, STATUS_NEU)] == [STATUS_NEU, STATUS_NEU]


def test_sql_sonderzeichen_werden_als_text_gespeichert(verbindung):
    ticket_id = erfasse_ticket(verbindung, "Portal", "x", "'; DROP TABLE tickets; --", "Test", "heute")
    assert lade_ticket(verbindung, ticket_id)["betreff"] == "'; DROP TABLE tickets; --"


def test_vorschlag_setzt_ticket_auf_in_pruefung(verbindung):
    ticket_id = erfasse_ticket(verbindung, "E-Mail", "A", "Drucker", "Geht nicht", "heute")
    speichere_vorschlag(verbindung, ticket_id, "Codex", VORSCHLAG)

    assert lade_ticket(verbindung, ticket_id)["status"] == STATUS_IN_PRUEFUNG
    assert len(lade_offene_vorschlaege(verbindung)) == 1


@pytest.mark.parametrize("eskalation, erwarteter_status", [(False, STATUS_BEANTWORTET), (True, STATUS_AN_FACHTEAM)])
def test_freigabe_uebernimmt_zuordnung_und_setzt_status(verbindung, eskalation, erwarteter_status):
    ticket_id = erfasse_ticket(verbindung, "E-Mail", "A", "Drucker", "Geht nicht", "heute")
    vorschlag_id = speichere_vorschlag(verbindung, ticket_id, "Codex", {**VORSCHLAG, "eskalation": eskalation})

    status = entscheide_vorschlag(verbindung, vorschlag_id, freigegeben=True)

    ticket = lade_ticket(verbindung, ticket_id)
    assert status == ticket["status"] == erwarteter_status
    assert ticket["kategorie"] == "drucker"
    assert lade_offene_vorschlaege(verbindung) == []


def test_ablehnung_setzt_ticket_zurueck_auf_neu(verbindung):
    ticket_id = erfasse_ticket(verbindung, "E-Mail", "A", "Drucker", "Geht nicht", "heute")
    vorschlag_id = speichere_vorschlag(verbindung, ticket_id, "Codex", VORSCHLAG)

    assert entscheide_vorschlag(verbindung, vorschlag_id, freigegeben=False) == STATUS_NEU
    assert lade_ticket(verbindung, ticket_id)["kategorie"] is None
