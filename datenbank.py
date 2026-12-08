"""Ticketsystem der Demo: Speichert Tickets, KI-Vorschläge und Klassifizierungen in SQLite.

Jede Funktion bekommt die Datenbankverbindung als Parameter. So laufen die Tests mit einer
Datenbank im Arbeitsspeicher (":memory:") und das Programm mit der Datei ticketsystem.db.
Alle SQL-Befehle nutzen Platzhalter (?), damit Eingaben nie als SQL ausgeführt werden.
"""
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE tickets (
    id TEXT PRIMARY KEY,
    quelle TEXT NOT NULL,
    eingang TEXT NOT NULL,
    absender TEXT NOT NULL,
    betreff TEXT NOT NULL,
    text TEXT NOT NULL,
    status TEXT NOT NULL,
    kategorie TEXT,
    level INTEGER,
    prioritaet TEXT,
    typ TEXT,
    change_erforderlich INTEGER,
    reaktion_min INTEGER,
    loesung_min INTEGER,
    erstkontakt_geloest INTEGER,
    bewertung INTEGER
);

CREATE TABLE ki_vorschlaege (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL REFERENCES tickets(id),
    quelle TEXT NOT NULL,
    kategorie TEXT,
    level INTEGER NOT NULL,
    prioritaet TEXT NOT NULL,
    artikel_id TEXT,
    eskalation INTEGER NOT NULL,
    antwortentwurf TEXT NOT NULL,
    status TEXT NOT NULL,
    antwort TEXT
);

CREATE TABLE klassifizierungen (
    ticket_id TEXT NOT NULL REFERENCES tickets(id),
    quelle TEXT NOT NULL,
    kategorie TEXT,
    level INTEGER NOT NULL,
    prioritaet TEXT NOT NULL,
    PRIMARY KEY (ticket_id, quelle)
);
"""

# Status eines Tickets im Ablauf (siehe EPK „Serviceanfrage bearbeiten“).
STATUS_NEU = "neu"
STATUS_IN_PRUEFUNG = "in_pruefung"
STATUS_BEANTWORTET = "beantwortet"
STATUS_AN_FACHTEAM = "an_fachteam"
STATUS_GESCHLOSSEN = "geschlossen"

# Status eines KI-Vorschlags: Ein Mensch entscheidet immer über die Freigabe.
VORSCHLAG_ZU_PRUEFEN = "zu_pruefen"
VORSCHLAG_FREIGEGEBEN = "freigegeben"
VORSCHLAG_ABGELEHNT = "abgelehnt"


def verbinde(pfad: Path | str) -> sqlite3.Connection:
    """Return eine Verbindung, die Zeilen als dict-ähnliche Objekte liefert und Fremdschlüssel prüft."""
    verbindung = sqlite3.connect(pfad)
    verbindung.row_factory = sqlite3.Row
    verbindung.execute("PRAGMA foreign_keys = ON")
    return verbindung


def setze_zurueck(verbindung: sqlite3.Connection) -> None:
    """Löscht alle Tabellen und legt sie leer neu an."""
    verbindung.executescript(
        "DROP TABLE IF EXISTS klassifizierungen;"
        "DROP TABLE IF EXISTS ki_vorschlaege;"
        "DROP TABLE IF EXISTS tickets;"
        + SCHEMA
    )


def ist_leer(verbindung: sqlite3.Connection) -> bool:
    """Return True, wenn die Tabellen fehlen oder noch kein Ticket gespeichert ist."""
    tabelle = verbindung.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'tickets'"
    ).fetchone()
    if tabelle is None:
        return True
    return verbindung.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0


def speichere_abgeschlossenes_ticket(verbindung: sqlite3.Connection, ticket: dict, ergebnis: dict) -> None:
    """Speichert ein Beispielticket mit seiner Soll-Zuordnung und dem (simulierten) Bearbeitungsergebnis."""
    soll = ticket["soll"]
    with verbindung:
        verbindung.execute(
            "INSERT INTO tickets (id, quelle, eingang, absender, betreff, text, status, kategorie, level,"
            " prioritaet, typ, change_erforderlich, reaktion_min, loesung_min, erstkontakt_geloest, bewertung)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                ticket["id"], ticket["quelle"], ticket["eingang"], ticket["absender"], ticket["betreff"],
                ticket["text"], STATUS_GESCHLOSSEN, soll["kategorie"], soll["level"], soll["prioritaet"],
                soll["typ"], soll["change_erforderlich"], ergebnis["reaktion_min"], ergebnis["loesung_min"],
                ergebnis["erstkontakt_geloest"], ergebnis["bewertung"],
            ),
        )


def naechste_ticket_id(verbindung: sqlite3.Connection, praefix: str) -> str:
    """Return die nächste freie ID mit dem Präfix, z. B. "N-004" nach "N-003"."""
    anzahl = verbindung.execute(
        "SELECT COUNT(*) FROM tickets WHERE id LIKE ?", (f"{praefix}-%",)
    ).fetchone()[0]
    return f"{praefix}-{anzahl + 1:03d}"


def erfasse_ticket(verbindung: sqlite3.Connection, quelle: str, absender: str, betreff: str,
                   text: str, eingang: str) -> str:
    """Legt ein neues, noch nicht eingeordnetes Ticket an und gibt seine ID zurück."""
    ticket_id = naechste_ticket_id(verbindung, "N")
    with verbindung:
        verbindung.execute(
            "INSERT INTO tickets (id, quelle, eingang, absender, betreff, text, status)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (ticket_id, quelle, eingang, absender, betreff, text, STATUS_NEU),
        )
    return ticket_id


def lade_tickets(verbindung: sqlite3.Connection, status: str | None = None) -> list[dict]:
    """Return alle Tickets, auf Wunsch nur die mit einem bestimmten Status."""
    if status is None:
        zeilen = verbindung.execute("SELECT * FROM tickets ORDER BY id").fetchall()
    else:
        zeilen = verbindung.execute(
            "SELECT * FROM tickets WHERE status = ? ORDER BY id", (status,)
        ).fetchall()
    return [dict(zeile) for zeile in zeilen]


def lade_ticket(verbindung: sqlite3.Connection, ticket_id: str) -> dict | None:
    """Return das Ticket mit der ID oder None, wenn es nicht existiert."""
    zeile = verbindung.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(zeile) if zeile else None


def speichere_vorschlag(verbindung: sqlite3.Connection, ticket_id: str, quelle: str, vorschlag: dict) -> int:
    """Speichert einen KI-Vorschlag zur Prüfung, setzt das Ticket auf „in Prüfung“ und gibt die ID zurück."""
    with verbindung:
        cursor = verbindung.execute(
            "INSERT INTO ki_vorschlaege (ticket_id, quelle, kategorie, level, prioritaet, artikel_id,"
            " eskalation, antwortentwurf, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                ticket_id, quelle, vorschlag["kategorie"], vorschlag["level"], vorschlag["prioritaet"],
                vorschlag["artikel_id"], vorschlag["eskalation"], vorschlag["antwortentwurf"],
                VORSCHLAG_ZU_PRUEFEN,
            ),
        )
        verbindung.execute("UPDATE tickets SET status = ? WHERE id = ?", (STATUS_IN_PRUEFUNG, ticket_id))
    return cursor.lastrowid


def lade_offene_vorschlaege(verbindung: sqlite3.Connection) -> list[dict]:
    """Return alle Vorschläge, die noch ein Mensch prüfen muss, mit Betreff des Tickets."""
    zeilen = verbindung.execute(
        "SELECT v.*, t.betreff FROM ki_vorschlaege v JOIN tickets t ON t.id = v.ticket_id"
        " WHERE v.status = ? ORDER BY v.id",
        (VORSCHLAG_ZU_PRUEFEN,),
    ).fetchall()
    return [dict(zeile) for zeile in zeilen]


def entscheide_vorschlag(verbindung: sqlite3.Connection, vorschlag_id: int, freigegeben: bool,
                         antwort: str | None = None) -> str:
    """Speichert die Entscheidung des Service Desks und gibt den neuen Ticketstatus zurück.

    Freigegeben: Das Ticket übernimmt Kategorie, Level und Priorität. Mit Eskalation geht es an das
    Fachteam, sonst gilt es als beantwortet. Abgelehnt: Das Ticket ist wieder „neu“ und wird manuell
    bearbeitet.
    """
    vorschlag = dict(verbindung.execute(
        "SELECT * FROM ki_vorschlaege WHERE id = ?", (vorschlag_id,)
    ).fetchone())

    if not freigegeben:
        neuer_status = STATUS_NEU
        with verbindung:
            verbindung.execute(
                "UPDATE ki_vorschlaege SET status = ? WHERE id = ?", (VORSCHLAG_ABGELEHNT, vorschlag_id)
            )
            verbindung.execute(
                "UPDATE tickets SET status = ? WHERE id = ?", (neuer_status, vorschlag["ticket_id"])
            )
        return neuer_status

    neuer_status = STATUS_AN_FACHTEAM if vorschlag["eskalation"] else STATUS_BEANTWORTET
    with verbindung:
        verbindung.execute(
            "UPDATE ki_vorschlaege SET status = ?, antwort = ? WHERE id = ?",
            (VORSCHLAG_FREIGEGEBEN, antwort or vorschlag["antwortentwurf"], vorschlag_id),
        )
        verbindung.execute(
            "UPDATE tickets SET status = ?, kategorie = ?, level = ?, prioritaet = ? WHERE id = ?",
            (neuer_status, vorschlag["kategorie"], vorschlag["level"], vorschlag["prioritaet"],
             vorschlag["ticket_id"]),
        )
    return neuer_status


def speichere_klassifizierung(verbindung: sqlite3.Connection, ticket_id: str, quelle: str,
                              vorschlag: dict) -> None:
    """Speichert die Zuordnung einer Quelle (Codex oder Schlüsselwortsuche) für die Auswertung."""
    with verbindung:
        verbindung.execute(
            "INSERT OR REPLACE INTO klassifizierungen (ticket_id, quelle, kategorie, level, prioritaet)"
            " VALUES (?, ?, ?, ?, ?)",
            (ticket_id, quelle, vorschlag["kategorie"], vorschlag["level"], vorschlag["prioritaet"]),
        )


def lade_klassifizierungen(verbindung: sqlite3.Connection) -> list[dict]:
    """Return alle gespeicherten Zuordnungen für die Auswertung."""
    zeilen = verbindung.execute("SELECT * FROM klassifizierungen ORDER BY ticket_id, quelle").fetchall()
    return [dict(zeile) for zeile in zeilen]
