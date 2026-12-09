"""Zeichnet die EPKs als SVG-Dateien in praesentation/generiert/epk/.

Start: python werkzeuge/erzeuge_epk.py

Jede EPK ist eine Liste von Elementen (Typ, Position, Text) und Kanten (von, nach, Knickpunkte).
Die Kanten verlaufen nur waagerecht und senkrecht, so kreuzen sich keine Pfeile. Gestrichelte
Rahmen sind nur eine Lesehilfe: In der Haupt-EPK markieren sie die Support-Level (wer eine Funktion
ausführt, zeigt in der EPK die Organisationseinheit), im Vorher-Nachher-Vergleich die KI-Schritte.
"""
from html import escape
from pathlib import Path

AUSGABE_ORDNER = Path(__file__).parent.parent / "praesentation" / "generiert" / "epk"

# Größen und Farben angelehnt an die ARIS-Notation.
BREITE, HOEHE = 184, 52
KONNEKTOR_RADIUS = 15
ORG_RX, ORG_RY = 62, 24
INFO_BREITE, INFO_HOEHE = 116, 44
SCHRIFT = 13.5
STIL = {
    "ereignis": ("#f6cfe2", "#a3336b"),
    "funktion": ("#cdeccd", "#2e7d32"),
    "wegweiser": ("#cdeccd", "#2e7d32"),
    "konnektor": ("#ffffff", "#333333"),
    "org": ("#fff1a8", "#a07c00"),
    "info": ("#d8e7fb", "#2f6db5"),
}
RAHMEN_FARBEN = {"1st": "#0f7c80", "2nd": "#6b46c1", "3rd": "#c05621", "ki": "#1d4ed8"}


def groesse(typ: str) -> tuple[float, float]:
    """Return halbe Breite und halbe Höhe eines Elements (für die Pfeilenden)."""
    if typ == "konnektor":
        return KONNEKTOR_RADIUS, KONNEKTOR_RADIUS
    if typ == "org":
        return ORG_RX, ORG_RY
    if typ == "info":
        return INFO_BREITE / 2, INFO_HOEHE / 2
    return BREITE / 2, HOEHE / 2


def text_svg(x: float, y: float, text: str, groesse_px: float = SCHRIFT, fett: bool = False) -> str:
    """Return mehrzeiligen, zentrierten Text; Zeilen werden mit \\n getrennt."""
    zeilen = text.split("\n")
    abstand = groesse_px * 1.2
    start = y - abstand * (len(zeilen) - 1) / 2
    gewicht = ' font-weight="700"' if fett else ""
    teile = [
        f'<tspan x="{x}" y="{start + i * abstand:.1f}">{escape(zeile)}</tspan>'
        for i, zeile in enumerate(zeilen)
    ]
    return (f'<text font-size="{groesse_px}"{gewicht} text-anchor="middle" '
            f'dominant-baseline="middle">{"".join(teile)}</text>')


def form_svg(element: dict) -> str:
    """Return die SVG-Form eines Elements mit Text."""
    typ, x, y, text = element["typ"], element["x"], element["y"], element["text"]
    fuellung, rand = STIL[typ]
    farben = f'fill="{fuellung}" stroke="{rand}" stroke-width="1.6"'
    b, h = BREITE / 2, HOEHE / 2

    if typ == "ereignis":
        spitze = 14
        punkte = [(x - b + spitze, y - h), (x + b - spitze, y - h), (x + b, y), (x + b - spitze, y + h),
                  (x - b + spitze, y + h), (x - b, y)]
        form = f'<polygon points="{" ".join(f"{px},{py}" for px, py in punkte)}" {farben}/>'
    elif typ == "funktion":
        form = f'<rect x="{x - b}" y="{y - h}" width="{BREITE}" height="{HOEHE}" rx="10" {farben}/>'
    elif typ == "wegweiser":
        # Prozesswegweiser: Funktion mit angedeutetem Ereignis dahinter = Verweis auf einen Teilprozess.
        form = (f'<rect x="{x - b + 8}" y="{y - h - 6}" width="{BREITE}" height="{HOEHE}" rx="10" {farben}/>'
                f'<rect x="{x - b}" y="{y - h}" width="{BREITE}" height="{HOEHE}" rx="10" {farben}/>')
    elif typ == "konnektor":
        form = f'<circle cx="{x}" cy="{y}" r="{KONNEKTOR_RADIUS}" {farben}/>'
        return form + text_svg(x, y + 0.5, text, 9.5, fett=True)
    elif typ == "org":
        form = f'<ellipse cx="{x}" cy="{y}" rx="{ORG_RX}" ry="{ORG_RY}" {farben}/>'
        return form + text_svg(x, y, text, 11.5)
    else:  # info
        form = (f'<rect x="{x - INFO_BREITE / 2}" y="{y - INFO_HOEHE / 2}" width="{INFO_BREITE}" '
                f'height="{INFO_HOEHE}" {farben}/>')
        return form + text_svg(x, y, text, 11.5)

    return form + text_svg(x, y, text)


def rahmen_svg(rahmen: dict) -> str:
    """Return einen gestrichelten Rahmen mit Beschriftung oben links oder oben rechts (Lesehilfe)."""
    x, y, b, h = rahmen["x"], rahmen["y"], rahmen["breite"], rahmen["hoehe"]
    farbe = RAHMEN_FARBEN[rahmen["art"]]
    schild_breite = len(rahmen["text"]) * 7.6 + 18
    schild_x = x + b - 12 - schild_breite if rahmen.get("schild") == "rechts" else x + 12
    return (
        f'<rect x="{x}" y="{y}" width="{b}" height="{h}" rx="14" fill="{farbe}" fill-opacity="0.05" '
        f'stroke="{farbe}" stroke-width="2" stroke-dasharray="8 6"/>'
        f'<rect x="{schild_x:.0f}" y="{y - 10}" width="{schild_breite:.0f}" height="20" rx="10" fill="#ffffff" '
        f'stroke="{farbe}" stroke-width="1.5"/>'
        f'<text x="{schild_x + schild_breite / 2:.0f}" y="{y + 0.5}" font-size="12.5" font-weight="700" '
        f'fill="{farbe}" text-anchor="middle" dominant-baseline="middle">{escape(rahmen["text"])}</text>'
    )


def kante_auf_rand(element: dict, richtung_x: float, richtung_y: float) -> tuple[float, float]:
    """Return den Punkt auf dem Rand des Elements in Richtung des nächsten Knickpunkts."""
    halbe_breite, halbe_hoehe = groesse(element["typ"])
    if richtung_y != 0:
        return element["x"], element["y"] + (halbe_hoehe if richtung_y > 0 else -halbe_hoehe)
    return element["x"] + (halbe_breite if richtung_x > 0 else -halbe_breite), element["y"]


def linie_svg(elemente: dict, kante: tuple) -> str:
    """Return eine Kante als Polylinie; Kontrollfluss mit Pfeil, Zuordnungen ohne Pfeil."""
    von, nach, knicke = kante[0], kante[1], list(kante[2]) if len(kante) > 2 else []
    start, ziel = elemente[von], elemente[nach]
    punkte = [(start["x"], start["y"]), *knicke, (ziel["x"], ziel["y"])]

    erster, zweiter = punkte[0], punkte[1]
    punkte[0] = kante_auf_rand(start, zweiter[0] - erster[0], zweiter[1] - erster[1])
    vorletzter, letzter = punkte[-2], punkte[-1]
    punkte[-1] = kante_auf_rand(ziel, vorletzter[0] - letzter[0], vorletzter[1] - letzter[1])

    zuordnung = start["typ"] in ("org", "info") or ziel["typ"] in ("org", "info")
    pfeil = "" if zuordnung else ' marker-end="url(#pfeil)"'
    farbe = "#8a8a8a" if zuordnung else "#333333"
    koordinaten = " ".join(f"{x},{y}" for x, y in punkte)
    return f'<polyline points="{koordinaten}" fill="none" stroke="{farbe}" stroke-width="1.6"{pfeil}/>'


def zeichne(elemente: dict, kanten: list[tuple], breite: int, hoehe: int, rahmen: list[dict]) -> str:
    """Return ein vollständiges SVG-Dokument mit der ganzen EPK."""
    # Rahmen ganz hinten, dann Formen, Linien zuletzt: So bleiben alle Pfeilspitzen sichtbar.
    inhalt = [rahmen_svg(eintrag) for eintrag in rahmen]
    inhalt += [form_svg(element) for element in elemente.values()]
    inhalt += [linie_svg(elemente, kante) for kante in kanten]
    x, y, b, h = 0, 0, breite, hoehe
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {b} {h}" '
        f'font-family="Segoe UI, Arial, sans-serif" fill="#1d2433">\n'
        '<defs><marker id="pfeil" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" '
        'markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>\n'
        f'<rect x="{x}" y="{y}" width="{b}" height="{h}" fill="#ffffff"/>\n'
        + "\n".join(inhalt) + "\n</svg>\n"
    )


def e(typ: str, x: float, y: float, text: str) -> dict:
    return {"typ": typ, "x": x, "y": y, "text": text}


def epk_serviceanfrage() -> tuple[dict, list[tuple], int, int, list[dict]]:
    """Hauptprozess: Eingang über alle Kanäle, 1st/2nd/3rd Level, Change, Abschluss."""
    a, b, c = 250, 760, 1130    # Spalten: 1st, 2nd und 3rd Level
    org_a, org_b, org_c = a - 172, b - 172, c - 172
    info_a = a + 160
    el = {
        "start_kunde": e("ereignis", 150, 40, "Anfrage per E-Mail, Telefon\noder Portal ist eingegangen"),
        "start_monitoring": e("ereignis", 370, 40, "Monitoring-Alarm\nist ausgelöst"),
        "x_eingang": e("konnektor", a, 105, "XOR"),
        "f_erfassen": e("funktion", a, 170, "Ticket erfassen"),
        "o_erfassen": e("org", org_a, 170, "Service Desk\n(1st Level)"),
        "i_erfassen": e("info", info_a, 170, "Ticketsystem"),
        "e_erfasst": e("ereignis", a, 240, "Ticket ist erfasst"),
        "f_priorisieren": e("funktion", a, 310, "Ticket kategorisieren\nund priorisieren"),
        "o_priorisieren": e("org", org_a, 310, "Service Desk\n(1st Level)"),
        "i_priorisieren": e("info", info_a, 310, "SLA-Prioritäten-\nmatrix"),
        "x_prio": e("konnektor", a, 375, "XOR"),
        "e_standard": e("ereignis", a, 440, "Ticket ist priorisiert\n(P2 bis P4)"),
        "e_p1": e("ereignis", c, 440, "Kritische Störung (P1)\nliegt vor"),
        "f_1st": e("funktion", a, 505, "Lösung mit Wissens-\nartikel erarbeiten"),
        "o_1st": e("org", org_a, 505, "Service Desk\n(1st Level)"),
        "i_1st": e("info", info_a, 505, "Wissens-\ndatenbank"),
        "x_1st": e("konnektor", a, 570, "XOR"),
        "e_1st_geloest": e("ereignis", a, 635, "Anfrage ist gelöst"),
        "e_fachsupport": e("ereignis", b, 635, "Fachsupport ist\nerforderlich"),
        "f_2nd": e("funktion", b, 700, "Störung analysieren\nund lösen"),
        "o_2nd": e("org", org_b, 700, "Fachsupport\n(2nd Level)"),
        "x_2nd": e("konnektor", b, 765, "XOR"),
        "e_2nd_geloest": e("ereignis", b, 830, "Lösung liegt vor"),
        "e_experten": e("ereignis", b + 200, 830, "Expertenwissen ist\nerforderlich"),
        "x_3rd_eingang": e("konnektor", c, 895, "XOR"),
        "f_3rd": e("funktion", c, 960, "Ursache analysieren und\nLösung erarbeiten"),
        "o_3rd": e("org", org_c, 960, "Expert:innen\n(3rd Level)"),
        "x_3rd": e("konnektor", c, 1025, "XOR"),
        "e_3rd_geloest": e("ereignis", c - 100, 1090, "Lösung ohne Change\nliegt vor"),
        "e_change": e("ereignis", c + 100, 1090, "Change ist\nerforderlich"),
        "w_change": e("wegweiser", c + 100, 1160, "Change Management\n(Teilprozess)"),
        "e_change_fertig": e("ereignis", c + 100, 1230, "Change-Verfahren\nist abgeschlossen"),
        "x_abschluss": e("konnektor", a, 1300, "XOR"),
        "f_mitteilen": e("funktion", a, 1365, "Lösung mitteilen und\nBestätigung einholen"),
        "o_mitteilen": e("org", org_a, 1365, "Service Desk\n(1st Level)"),
        "i_mitteilen": e("info", info_a, 1365, "Ticketsystem"),
        "e_bestaetigt": e("ereignis", a, 1435, "Lösung ist bestätigt"),
        "f_schliessen": e("funktion", a, 1505, "Ticket dokumentieren\nund schließen"),
        "o_schliessen": e("org", org_a, 1505, "Service Desk\n(1st Level)"),
        "i_schliessen": e("info", info_a, 1505, "Wissens-\ndatenbank"),
        "e_geschlossen": e("ereignis", a, 1575, "Ticket ist geschlossen"),
    }
    kanten = [
        ("start_kunde", "x_eingang", [(150, 105)]),
        ("start_monitoring", "x_eingang", [(370, 105)]),
        ("x_eingang", "f_erfassen"), ("f_erfassen", "e_erfasst"), ("e_erfasst", "f_priorisieren"),
        ("f_priorisieren", "x_prio"), ("x_prio", "e_standard"),
        ("x_prio", "e_p1", [(c, 375)]),
        ("e_standard", "f_1st"), ("f_1st", "x_1st"), ("x_1st", "e_1st_geloest"),
        ("x_1st", "e_fachsupport", [(b, 570)]),
        ("e_fachsupport", "f_2nd"), ("f_2nd", "x_2nd"), ("x_2nd", "e_2nd_geloest"),
        ("x_2nd", "e_experten", [(b + 200, 765)]),
        ("e_p1", "x_3rd_eingang"),
        ("e_experten", "x_3rd_eingang", [(b + 200, 895)]),
        ("x_3rd_eingang", "f_3rd"), ("f_3rd", "x_3rd"),
        ("x_3rd", "e_3rd_geloest", [(c - 100, 1025)]),
        ("x_3rd", "e_change", [(c + 100, 1025)]),
        ("e_change", "w_change"), ("w_change", "e_change_fertig"),
        ("e_1st_geloest", "x_abschluss"),
        ("e_2nd_geloest", "x_abschluss", [(b, 1300)]),
        ("e_3rd_geloest", "x_abschluss", [(c - 100, 1300)]),
        ("e_change_fertig", "x_abschluss", [(c + 100, 1300)]),
        ("x_abschluss", "f_mitteilen"), ("f_mitteilen", "e_bestaetigt"),
        ("e_bestaetigt", "f_schliessen"), ("f_schliessen", "e_geschlossen"),
    ]
    kanten += [(f"o_{name}", f"f_{name}") for name in
               ("erfassen", "priorisieren", "1st", "2nd", "3rd", "mitteilen", "schliessen")]
    kanten += [(f"i_{name}", f"f_{name}") for name in
               ("erfassen", "priorisieren", "1st", "mitteilen", "schliessen")]
    rahmen = [
        {"art": "1st", "x": 8, "y": 128, "breite": 478, "hoehe": 544, "text": "1st Level · Service Desk"},
        {"art": "2nd", "x": 512, "y": 598, "breite": 552, "hoehe": 268, "text": "2nd Level · Fachsupport"},
        {"art": "3rd", "x": 884, "y": 914, "breite": 456, "hoehe": 354, "text": "3rd Level · Expert:innen"},
        {"art": "1st", "x": 8, "y": 1280, "breite": 478, "hoehe": 330, "text": "1st Level · Service Desk"},
    ]
    return el, kanten, 1350, 1625, rahmen


def epk_change() -> tuple[dict, list[tuple], int, int, list[dict]]:
    """Teilprozess Change Management mit Wirtschaftlichkeitsprüfung durch Expert:innen."""
    a, b = 250, 700
    el = {
        "e_start": e("ereignis", a, 40, "Change ist\nerforderlich"),
        "f_rfc": e("funktion", a, 110, "Request for Change\n(RFC) erstellen"),
        "o_rfc": e("org", a - 172, 110, "Expert:innen\n(3rd Level)"),
        "i_rfc": e("info", a + 160, 110, "RFC"),
        "e_rfc": e("ereignis", a, 180, "RFC liegt vor"),
        "f_pruefen": e("funktion", a, 250, "Wirtschaftlichkeit\nprüfen"),
        "o_pruefen": e("org", a - 172, 250, "Change Advisory\nBoard (CAB)"),
        "i_pruefen": e("info", a + 160, 250, "Kosten-Nutzen-\nRechnung"),
        "x_entscheidung": e("konnektor", a, 315, "XOR"),
        "e_genehmigt": e("ereignis", a, 380, "Change ist\ngenehmigt"),
        "e_abgelehnt": e("ereignis", b, 380, "Change ist\nabgelehnt"),
        "f_umsetzen": e("funktion", a, 450, "Change planen,\ntesten und umsetzen"),
        "o_umsetzen": e("org", a - 172, 450, "Expert:innen\n(3rd Level)"),
        "e_umgesetzt": e("ereignis", a, 520, "Change ist\numgesetzt"),
        "f_review": e("funktion", a, 590, "Change bewerten\n(Review)"),
        "o_review": e("org", a - 172, 590, "Change\nManager"),
        "f_workaround": e("funktion", b, 450, "Workaround dokumen-\ntieren und informieren"),
        "o_workaround": e("org", b + 172, 450, "Expert:innen\n(3rd Level)"),
        "x_ende": e("konnektor", a, 655, "XOR"),
        "e_ende": e("ereignis", a, 720, "Change-Verfahren\nist abgeschlossen"),
    }
    kanten = [
        ("e_start", "f_rfc"), ("f_rfc", "e_rfc"), ("e_rfc", "f_pruefen"), ("f_pruefen", "x_entscheidung"),
        ("x_entscheidung", "e_genehmigt"), ("x_entscheidung", "e_abgelehnt", [(b, 315)]),
        ("e_genehmigt", "f_umsetzen"), ("f_umsetzen", "e_umgesetzt"), ("e_umgesetzt", "f_review"),
        ("f_review", "x_ende"), ("e_abgelehnt", "f_workaround"),
        ("f_workaround", "x_ende", [(b, 655)]), ("x_ende", "e_ende"),
        ("o_rfc", "f_rfc"), ("i_rfc", "f_rfc"), ("o_pruefen", "f_pruefen"), ("i_pruefen", "f_pruefen"),
        ("o_umsetzen", "f_umsetzen"), ("o_review", "f_review"), ("o_workaround", "f_workaround"),
    ]
    return el, kanten, 940, 760, []


def epk_ki_vorher() -> tuple[dict, list[tuple], int, int, list[dict]]:
    """Ausschnitt aus PS1: die Funktion, die mit KI verfeinert wird (Vorher-Nachher-Vergleich)."""
    a = 250
    el = {
        "e_start": e("ereignis", a, 30, "Ticket ist erfasst"),
        "f_priorisieren": e("funktion", a, 115, "Ticket kategorisieren\nund priorisieren"),
        "o_priorisieren": e("org", a - 172, 115, "Service Desk\n(1st Level)"),
        "i_priorisieren": e("info", a + 160, 115, "SLA-Prioritäten-\nmatrix"),
        "e_ende": e("ereignis", a, 200, "Ticket ist\npriorisiert"),
    }
    kanten = [
        ("e_start", "f_priorisieren"), ("f_priorisieren", "e_ende"),
        ("o_priorisieren", "f_priorisieren"), ("i_priorisieren", "f_priorisieren"),
    ]
    rahmen = [{"art": "ki", "x": 8, "y": 78, "breite": 472, "hoehe": 74, "schild": "rechts",
               "text": "wird mit KI verfeinert"}]
    return el, kanten, 490, 235, rahmen


def epk_ki() -> tuple[dict, list[tuple], int, int, list[dict]]:
    """Verfeinerung von „Ticket kategorisieren und priorisieren“ mit KI-Unterstützung (PS2)."""
    a, b = 250, 700
    el = {
        "e_start": e("ereignis", a, 40, "Ticket ist erfasst"),
        "f_filtern": e("funktion", a, 110, "Personendaten\nentfernen"),
        "o_filtern": e("org", a - 172, 110, "Backend-Dienst\n(automatisch)"),
        "i_filtern": e("info", a + 160, 110, "Tickettext"),
        "e_gefiltert": e("ereignis", a, 180, "Text ist\npseudonymisiert"),
        "f_ki": e("funktion", a, 250, "Einordnung und Ant-\nwortentwurf erzeugen"),
        "o_ki": e("org", a - 172, 250, "KI (GPT über\nCodex / API)"),
        "i_ki": e("info", a + 160, 250, "System-Prompt,\nWissensartikel"),
        "e_antwort": e("ereignis", a, 320, "KI-Aufruf ist\nbeendet"),
        "f_pruefen": e("funktion", a, 390, "Antwort automatisch\nprüfen"),
        "o_pruefen": e("org", a - 172, 390, "Backend-Dienst\n(automatisch)"),
        "x_gueltig": e("konnektor", a, 455, "XOR"),
        "e_gueltig": e("ereignis", a, 520, "Vorschlag ist gültig"),
        "e_ungueltig": e("ereignis", b, 520, "Antwort ist ungültig oder\nKI nicht erreichbar"),
        "f_ersatz": e("funktion", b, 590, "Mit Schlüsselwort-\nsuche einordnen"),
        "o_ersatz": e("org", b + 172, 590, "Backend-Dienst\n(automatisch)"),
        "e_ersatz": e("ereignis", b, 660, "Ersatzvorschlag\nliegt vor"),
        "x_zusammen": e("konnektor", a, 725, "XOR"),
        "f_freigeben": e("funktion", a, 790, "Entwurf prüfen, korri-\ngieren und freigeben"),
        "o_freigeben": e("org", a - 172, 790, "Service Desk\n(1st Level)"),
        "x_ergebnis": e("konnektor", a, 855, "XOR"),
        "e_beantwortet": e("ereignis", 50 + 92, 925, "Antwort ist\nversendet"),
        "e_eskaliert": e("ereignis", a + 200, 925, "Ticket ist an Fach-\nteam eskaliert"),
        "e_manuell": e("ereignis", a + 400, 925, "Ticket wird manuell\nbearbeitet"),
    }
    kanten = [
        ("e_start", "f_filtern"), ("f_filtern", "e_gefiltert"), ("e_gefiltert", "f_ki"),
        ("f_ki", "e_antwort"), ("e_antwort", "f_pruefen"), ("f_pruefen", "x_gueltig"),
        ("x_gueltig", "e_gueltig"), ("x_gueltig", "e_ungueltig", [(b, 455)]),
        ("e_ungueltig", "f_ersatz"), ("f_ersatz", "e_ersatz"),
        ("e_gueltig", "x_zusammen"), ("e_ersatz", "x_zusammen", [(b, 725)]),
        ("x_zusammen", "f_freigeben"), ("f_freigeben", "x_ergebnis"),
        ("x_ergebnis", "e_beantwortet", [(142, 855)]),
        ("x_ergebnis", "e_eskaliert", [(a + 200, 855)]),
        ("x_ergebnis", "e_manuell", [(a + 400, 855)]),
        ("o_filtern", "f_filtern"), ("i_filtern", "f_filtern"), ("o_ki", "f_ki"), ("i_ki", "f_ki"),
        ("o_pruefen", "f_pruefen"), ("o_ersatz", "f_ersatz"), ("o_freigeben", "f_freigeben"),
    ]
    # Nur die neuen, automatischen Schritte; die Freigabe durch den Menschen gab es schon vorher.
    rahmen = [{"art": "ki", "x": 6, "y": 76, "breite": 930, "hoehe": 622, "schild": "rechts",
               "text": "neu: KI-Unterstützung (automatisch)"}]
    return el, kanten, 940, 965, rahmen


def main() -> None:
    AUSGABE_ORDNER.mkdir(parents=True, exist_ok=True)

    epks = {
        "serviceanfrage.svg": epk_serviceanfrage,
        "change.svg": epk_change,
        "ki-vorher.svg": epk_ki_vorher,
        "ki.svg": epk_ki,
    }
    for dateiname, epk in epks.items():
        elemente, kanten, breite, hoehe, rahmen = epk()
        (AUSGABE_ORDNER / dateiname).write_text(
            zeichne(elemente, kanten, breite, hoehe, rahmen), encoding="utf-8"
        )
    print(f"EPKs gespeichert in {AUSGABE_ORDNER}")


if __name__ == "__main__":
    main()
