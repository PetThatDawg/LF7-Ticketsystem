import pytest

from kennzahlen import csat_quote, fcr_quote, quote, sla_einhaltung, sla_eingehalten, trefferquote, verteilung

P3 = {"id": "P3", "name": "Normale Störung", "reaktion_min": 240, "loesung_min": 1620}
P1 = {"id": "P1", "name": "Kritischer Ausfall", "reaktion_min": 15, "loesung_min": 240}


def ticket(**werte):
    """Return ein abgeschlossenes Beispielticket; nur die genannten Felder weichen vom Standard ab."""
    standard = {"id": "T-001", "prioritaet": "P3", "reaktion_min": 100, "loesung_min": 1000,
                "erstkontakt_geloest": False, "bewertung": None, "level": 1, "kategorie": "drucker"}
    return {**standard, **werte}


# --- quote ---
@pytest.mark.parametrize("teil, gesamt, erwartet", [(1, 4, 25.0), (2, 3, 66.7), (0, 5, 0.0)])
def test_quote_gibt_prozent_mit_einer_nachkommastelle_zurueck(teil, gesamt, erwartet):
    assert quote(teil, gesamt) == erwartet


def test_quote_gibt_none_zurueck_wenn_keine_daten_vorliegen():
    assert quote(0, 0) is None


# --- sla_eingehalten ---
@pytest.mark.parametrize("reaktion, loesung", [(240, 1620), (10, 10)])
def test_sla_eingehalten_ist_true_bis_einschliesslich_frist(reaktion, loesung):
    assert sla_eingehalten(ticket(reaktion_min=reaktion, loesung_min=loesung), P3) is True


@pytest.mark.parametrize("reaktion, loesung", [(241, 1000), (100, 1621)])
def test_sla_eingehalten_ist_false_wenn_eine_frist_ueberschritten_ist(reaktion, loesung):
    assert sla_eingehalten(ticket(reaktion_min=reaktion, loesung_min=loesung), P3) is False


# --- sla_einhaltung (KPI 1) ---
def test_sla_einhaltung_rechnet_gesamt_und_je_prioritaet():
    tickets = [
        ticket(),                                                # P3 eingehalten
        ticket(loesung_min=2000),                                # P3 verletzt
        ticket(prioritaet="P1", reaktion_min=10, loesung_min=200),  # P1 eingehalten
    ]
    ergebnis = sla_einhaltung(tickets, [P1, P3])

    assert ergebnis["quote"] == 66.7
    assert ergebnis["je_prioritaet"][0] == {"prioritaet": "P1", "name": "Kritischer Ausfall",
                                            "anzahl": 1, "eingehalten": 1, "quote": 100.0}
    assert ergebnis["je_prioritaet"][1]["quote"] == 50.0


def test_sla_einhaltung_ignoriert_offene_tickets():
    tickets = [ticket(), ticket(reaktion_min=None, loesung_min=None)]
    assert sla_einhaltung(tickets, [P3])["quote"] == 100.0


# --- fcr_quote (KPI 2) ---
def test_fcr_quote_zaehlt_beim_erstkontakt_geloeste_tickets():
    tickets = [ticket(erstkontakt_geloest=True), ticket(), ticket(), ticket(erstkontakt_geloest=True)]
    assert fcr_quote(tickets) == {"quote": 50.0, "geloest": 2, "anzahl": 4}


# --- csat_quote (KPI 3) ---
def test_csat_quote_zaehlt_nur_abgegebene_bewertungen():
    tickets = [ticket(bewertung=5), ticket(bewertung=4), ticket(bewertung=2), ticket(bewertung=None)]
    ergebnis = csat_quote(tickets)

    assert ergebnis["quote"] == 66.7
    assert ergebnis["anzahl"] == 3
    assert ergebnis["verteilung"] == {1: 0, 2: 1, 3: 0, 4: 1, 5: 1}


# --- verteilung ---
def test_verteilung_zaehlt_werte_eines_feldes():
    tickets = [ticket(level=1), ticket(level=2), ticket(level=1)]
    assert verteilung(tickets, "level") == {1: 2, 2: 1}


# --- trefferquote ---
def test_trefferquote_vergleicht_je_quelle_mit_der_soll_zuordnung():
    tickets = [ticket(id="T-001", kategorie="drucker", level=1, prioritaet="P3"),
               ticket(id="T-002", kategorie="konto", level=2, prioritaet="P4")]
    klassifizierungen = [
        {"ticket_id": "T-001", "quelle": "Codex", "kategorie": "drucker", "level": 1, "prioritaet": "P3"},
        {"ticket_id": "T-002", "quelle": "Codex", "kategorie": "konto", "level": 1, "prioritaet": "P4"},
        {"ticket_id": "T-001", "quelle": "Schlüsselwortsuche", "kategorie": None, "level": 1, "prioritaet": "P3"},
    ]
    ergebnis = trefferquote(klassifizierungen, tickets)

    assert ergebnis[0] == {"quelle": "Codex", "anzahl": 2, "kategorie": 100.0, "level": 50.0, "prioritaet": 100.0}
    assert ergebnis[1]["kategorie"] == 0.0
