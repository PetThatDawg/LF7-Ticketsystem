"""Service-Desk-Demo der IT-Solution GmbH: Ticketsystem mit KI-Unterstützung im 1st Level.

Start: python servicedesk.py   (unter Windows: Doppelklick auf „Demo starten.cmd“)

Diese Datei ist die einzige mit Ein- und Ausgabe (input/print). Die Logik liegt in
datenbank.py, ki_assistent.py, simulation.py und kennzahlen.py und ist dort getestet.
"""
import json
import random
from datetime import datetime
from pathlib import Path

import datenbank
import kennzahlen
import ki_assistent
from simulation import simuliere_bearbeitung

ORDNER = Path(__file__).parent
DATENBANK_DATEI = ORDNER / "ticketsystem.db"
DATEN_ORDNER = ORDNER / "daten"
PRAESENTATIONSDATEN_DATEI = ORDNER / "praesentation" / "generiert" / "daten.js"
SIMULATIONS_SEED = 2026
LINIE = "-" * 72

MENUE = """
=== IT-Solution GmbH · Service Desk (Demo) ===
1  Tickets anzeigen
2  Neues Ticket erfassen
3  Monitoring-Alarm simulieren
4  Ticket mit KI vorbereiten
5  KI-Entwürfe prüfen und freigeben (Service Desk)
6  Kennzahlen (KPIs) anzeigen
7  KI-Auswertung über alle Beispieltickets
8  Präsentationsdaten exportieren
9  Datenbank neu aufbauen
0  Beenden"""


def lade_json(dateiname: str):
    """Return den Inhalt einer JSON-Datei aus dem Ordner daten/."""
    with open(DATEN_ORDNER / dateiname, encoding="utf-8") as datei:
        return json.load(datei)


def jetzt() -> str:
    """Return Datum und Uhrzeit im Format der Beispieltickets, z. B. "08.12. 14:05"."""
    return datetime.now().strftime("%d.%m. %H:%M")


def baue_datenbank_auf(verbindung, tickets: list[dict], sla: dict) -> None:
    """Legt die Tabellen neu an und speichert alle Beispieltickets mit simulierter Bearbeitung."""
    datenbank.setze_zurueck(verbindung)
    fristen = {prioritaet["id"]: prioritaet for prioritaet in sla["prioritaeten"]}
    zufall = random.Random(SIMULATIONS_SEED)
    for ticket in tickets:
        soll = ticket["soll"]
        ergebnis = simuliere_bearbeitung(soll["level"], fristen[soll["prioritaet"]], zufall)
        datenbank.speichere_abgeschlossenes_ticket(verbindung, ticket, ergebnis)


def zeige_tickets(verbindung) -> None:
    print(LINIE)
    print(f"{'ID':<6} {'Status':<12} {'Quelle':<10} {'Prio':<4} {'Lvl':<3} Betreff")
    for ticket in datenbank.lade_tickets(verbindung):
        print(f"{ticket['id']:<6} {ticket['status']:<12} {ticket['quelle']:<10} "
              f"{ticket['prioritaet'] or '-':<4} {ticket['level'] or '-':<3} {ticket['betreff'][:40]}")
    print(LINIE)


def erfasse_neues_ticket(verbindung, beispieltickets: list[dict]) -> None:
    """Fragt ein Ticket ab: eigener Text oder Kopie eines Beispieltickets (z. B. T-003)."""
    auswahl = input("Beispielticket übernehmen (z. B. T-003) oder Enter für eigene Eingabe: ").strip().upper()
    vorlage = next((ticket for ticket in beispieltickets if ticket["id"] == auswahl), None)

    if vorlage:
        absender, betreff, text = vorlage["absender"], vorlage["betreff"], vorlage["text"]
    else:
        absender = input("Absender: ").strip() or "Unbekannt"
        betreff = input("Betreff: ").strip()
        text = input("Beschreibung: ").strip()
        if not betreff and not text:
            print("Kein Ticket erfasst: Betreff und Beschreibung sind leer.")
            return

    ticket_id = datenbank.erfasse_ticket(verbindung, "E-Mail", absender, betreff, text, jetzt())
    print(f"Ticket {ticket_id} wurde erfasst (Status: neu).")


def simuliere_monitoring_alarm(verbindung) -> None:
    """Legt ein Ticket an, wie es ein Monitoring-System bei einem Ausfall automatisch erzeugen würde."""
    ticket_id = datenbank.erfasse_ticket(
        verbindung, "Monitoring", "Monitoring-System",
        "Monitoring: Mailserver SRV-MAIL nicht erreichbar",
        "Der Mailserver SRV-MAIL antwortet seit 3 Minuten nicht auf Ping und SMTP-Prüfung. "
        "Betroffen: E-Mail-Versand und -Empfang für alle Mitarbeitenden.",
        jetzt(),
    )
    print(f"Monitoring hat Ticket {ticket_id} automatisch erzeugt (Status: neu).")


def zeige_vorschlag(vorschlag: dict) -> None:
    print(f"  Kategorie:  {vorschlag['kategorie'] or 'unklar'}")
    print(f"  Level:      {vorschlag['level']}   Priorität: {vorschlag['prioritaet']}")
    print(f"  Artikel:    {vorschlag['artikel_id'] or '-'}")
    print(f"  Eskalation: {'ja, an das Fachteam' if vorschlag['eskalation'] else 'nein'}")
    print(f"  Entwurf:    {vorschlag['antwortentwurf']}")


def bereite_ticket_mit_ki_vor(verbindung, kategorien: list[dict], artikel: list[dict]) -> None:
    neue = datenbank.lade_tickets(verbindung, datenbank.STATUS_NEU)
    if not neue:
        print("Keine neuen Tickets. Erfassen Sie zuerst ein Ticket (2) oder einen Alarm (3).")
        return
    for ticket in neue:
        print(f"  {ticket['id']}  {ticket['betreff']}")
    ticket_id = input("Welches Ticket? ").strip().upper()
    ticket = next((eintrag for eintrag in neue if eintrag["id"] == ticket_id), None)
    if ticket is None:
        print("Dieses Ticket ist nicht neu oder existiert nicht.")
        return

    print(LINIE)
    print("An die KI gesendet (ohne Personendaten):")
    print(ki_assistent.entferne_personendaten(ticket["text"], ticket["absender"]))
    print(LINIE)
    print("KI wird gefragt …", flush=True)
    ergebnis = ki_assistent.bereite_ticket_vor(ticket, kategorien, artikel)
    if ergebnis["hinweis"]:
        print(f"Hinweis: {ergebnis['hinweis']} Die Schlüsselwortsuche übernimmt.")

    print(f"Vorschlag ({ergebnis['quelle']}):")
    zeige_vorschlag(ergebnis["vorschlag"])
    datenbank.speichere_vorschlag(verbindung, ticket["id"], ergebnis["quelle"], ergebnis["vorschlag"])
    print("Der Entwurf wartet auf die Prüfung durch den Service Desk (5).")


def pruefe_entwuerfe(verbindung) -> None:
    """Der Mensch entscheidet: freigeben, vor der Freigabe bearbeiten oder ablehnen."""
    offene = datenbank.lade_offene_vorschlaege(verbindung)
    if not offene:
        print("Keine Entwürfe zu prüfen.")
        return

    for vorschlag in offene:
        print(LINIE)
        print(f"Ticket {vorschlag['ticket_id']}: {vorschlag['betreff']}  (Quelle: {vorschlag['quelle']})")
        zeige_vorschlag(vorschlag)
        auswahl = input("[f]reigeben, [b]earbeiten, [a]blehnen, Enter = später: ").strip().lower()

        if auswahl == "f":
            status = datenbank.entscheide_vorschlag(verbindung, vorschlag["id"], freigegeben=True)
        elif auswahl == "b":
            antwort = input("Korrigierte Antwort: ").strip()
            status = datenbank.entscheide_vorschlag(verbindung, vorschlag["id"], freigegeben=True,
                                                    antwort=antwort or None)
        elif auswahl == "a":
            status = datenbank.entscheide_vorschlag(verbindung, vorschlag["id"], freigegeben=False)
        else:
            continue
        print(f"Neuer Ticketstatus: {status}")


def formatiere_quote(wert: float | None) -> str:
    return "keine Daten" if wert is None else f"{wert:.1f} %".replace(".", ",")


def zeige_kennzahlen(verbindung, sla: dict) -> None:
    bericht = kennzahlen.erstelle_bericht(
        datenbank.lade_tickets(verbindung), datenbank.lade_klassifizierungen(verbindung), sla
    )
    ziele = bericht["ziele"]
    print(LINIE)
    print(f"Abgeschlossene Tickets: {bericht['anzahl_tickets']}  (simulierte Beispieldaten)")
    print(f"KPI 1  SLA-Einhaltung: {formatiere_quote(bericht['sla_einhaltung']['quote'])}"
          f"   Ziel: mind. {ziele['sla_einhaltung_prozent']} %")
    for zeile in bericht["sla_einhaltung"]["je_prioritaet"]:
        print(f"         {zeile['prioritaet']} {zeile['name']:<20} {zeile['eingehalten']:>3} von "
              f"{zeile['anzahl']:>3}  {formatiere_quote(zeile['quote'])}")
    print(f"KPI 2  First Contact Resolution: {formatiere_quote(bericht['fcr']['quote'])}"
          f"   Ziel: mind. {ziele['fcr_prozent']} %")
    print(f"KPI 3  Kundenzufriedenheit (CSAT): {formatiere_quote(bericht['csat']['quote'])}"
          f"   Ziel: mind. {ziele['csat_prozent']} %")
    for treffer in bericht["trefferquote"]:
        print(f"Trefferquote {treffer['quelle']}: Kategorie {formatiere_quote(treffer['kategorie'])}, "
              f"Level {formatiere_quote(treffer['level'])}, Priorität {formatiere_quote(treffer['prioritaet'])}")
    print(LINIE)


def werte_ki_aus(verbindung, beispieltickets: list[dict], kategorien: list[dict], artikel: list[dict]) -> None:
    """Ordnet alle Beispieltickets ein und vergleicht mit der Soll-Zuordnung (Qualitätssicherung)."""
    mit_codex = input("Mit Codex auswerten? Dauert pro Ticket einige Sekunden. (j/n): ").strip().lower() == "j"
    frage_ki = ki_assistent.frage_codex if mit_codex else ki_assistent.ohne_ki

    for nummer, ticket in enumerate(beispieltickets, start=1):
        ergebnis = ki_assistent.bereite_ticket_vor(ticket, kategorien, artikel, frage_ki)
        datenbank.speichere_klassifizierung(verbindung, ticket["id"], ergebnis["quelle"], ergebnis["vorschlag"])
        print(f"{nummer:>3}/{len(beispieltickets)} {ticket['id']} → "
              f"{ergebnis['vorschlag']['kategorie'] or 'unklar'} ({ergebnis['quelle']})", flush=True)
    print("Fertig. Die Trefferquote steht unter Kennzahlen (6).")


def exportiere_praesentationsdaten(verbindung, sla: dict) -> None:
    """Schreibt den Bericht als JavaScript-Datei, die die Präsentation ohne Server laden kann."""
    bericht = kennzahlen.erstelle_bericht(
        datenbank.lade_tickets(verbindung), datenbank.lade_klassifizierungen(verbindung), sla
    )
    bericht["erstellt"] = jetzt()
    inhalt = json.dumps(bericht, ensure_ascii=False, indent=2)
    PRAESENTATIONSDATEN_DATEI.parent.mkdir(parents=True, exist_ok=True)
    PRAESENTATIONSDATEN_DATEI.write_text(f"window.BERICHT = {inhalt};\n", encoding="utf-8")
    print(f"Gespeichert: {PRAESENTATIONSDATEN_DATEI}")


def main() -> None:
    beispieltickets = lade_json("tickets.json")
    kategorien = lade_json("kategorien.json")
    artikel = lade_json("wissensartikel.json")
    sla = lade_json("sla.json")

    verbindung = datenbank.verbinde(DATENBANK_DATEI)
    if datenbank.ist_leer(verbindung):
        baue_datenbank_auf(verbindung, beispieltickets, sla)
        print(f"Datenbank mit {len(beispieltickets)} Beispieltickets angelegt.")

    while True:
        print(MENUE)
        try:
            auswahl = input("Auswahl: ").strip()
        except (EOFError, KeyboardInterrupt):
            auswahl = "0"

        if auswahl == "0":
            print("Auf Wiedersehen!")
            break
        elif auswahl == "1":
            zeige_tickets(verbindung)
        elif auswahl == "2":
            erfasse_neues_ticket(verbindung, beispieltickets)
        elif auswahl == "3":
            simuliere_monitoring_alarm(verbindung)
        elif auswahl == "4":
            bereite_ticket_mit_ki_vor(verbindung, kategorien, artikel)
        elif auswahl == "5":
            pruefe_entwuerfe(verbindung)
        elif auswahl == "6":
            zeige_kennzahlen(verbindung, sla)
        elif auswahl == "7":
            werte_ki_aus(verbindung, beispieltickets, kategorien, artikel)
        elif auswahl == "8":
            exportiere_praesentationsdaten(verbindung, sla)
        elif auswahl == "9":
            baue_datenbank_auf(verbindung, beispieltickets, sla)
            print("Datenbank neu aufgebaut. Neue Tickets und Entwürfe wurden gelöscht.")
        else:
            print("Bitte eine Zahl von 0 bis 9 eingeben.")

    verbindung.close()


if __name__ == "__main__":
    main()
