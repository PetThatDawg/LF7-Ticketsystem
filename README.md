# IT-Solution GmbH – Service Desk mit KI-Unterstützung

Projekt für Lernfeld 6 (IT5bgh): Support-Struktur mit 1st, 2nd und 3rd Level, Prozesse als EPK,
SLA mit drei KPIs (Pflichtschwerpunkt 1) und ein Ticketsystem mit KI im 1st Level
(Pflichtschwerpunkt 2, Option 1).

- **Präsentation:** [`praesentation/index.html`](praesentation/index.html) im Browser öffnen
  (← → blättern, `N` Sprechernotizen, `F` Vollbild, Klick auf eine EPK vergrößert sie).
  Als PDF: im Browser drucken, „Als PDF speichern“, Hintergrundgrafiken an.
- **EPKs:** [`praesentation/generiert/epk/`](praesentation/generiert/epk/) – erzeugt mit `python werkzeuge/erzeuge_epk.py`
- **Demo:** `servicedesk.py` (unter Windows: Doppelklick auf `Demo starten.cmd`)
- **Live-Demo im Fachgespräch:** Drehbuch und Checkliste in [`docs/live-demo.md`](docs/live-demo.md)

## Aufbau

| Datei | Aufgabe |
| --- | --- |
| `servicedesk.py` | Menü der Demo – die einzige Datei mit Ein- und Ausgabe |
| `datenbank.py` | Ticketsystem in SQLite: Tickets, KI-Vorschläge, Klassifizierungen |
| `ki_assistent.py` | Personendaten entfernen, Prompt bauen, Codex fragen, Antwort prüfen, Ersatzlösung, Eskalationsregeln |
| `kennzahlen.py` | KPIs: SLA-Einhaltungsquote, First Contact Resolution, Kundenzufriedenheit; Trefferquote |
| `simulation.py` | Reproduzierbare Bearbeitungszeiten und Bewertungen für die Beispieltickets |
| `daten/` | Tickets aus der Aufgabe (englisch) mit Soll-Zuordnung, SLA, Kategorien, Wissensartikel |
| `praesentation/` | Folien: `index.html`, `css/`, `js/` (von Hand gepflegt) |
| `praesentation/generiert/` | `daten.js` und `epk/*.svg` – erzeugt, **nie von Hand ändern** |
| `werkzeuge/` | `erzeuge_epk.py`: zeichnet die EPKs |
| `docs/` | `live-demo.md`: Drehbuch für die Live-Demo |
| `tests/` | Tests mit pytest |
| `archiv/` | Erster Stand: regelbasierter Chatbot und Kurznotizen |

Die erzeugten Dateien sind bewusst im Git: `daten.js` mit der Codex-Auswertung entsteht nur auf dem
Rechner mit Codex-Zugang, und die Präsentation soll ohne Python direkt im Browser laufen.

## Voraussetzungen

- Python 3.10 oder neuer – das Programm nutzt nur die Standardbibliothek.
- Für die KI: [Codex-CLI](https://github.com/openai/codex) mit dem eigenen ChatGPT-Konto (siehe unten).
  Ohne Codex läuft die Demo trotzdem: Dann ordnet die Schlüsselwortsuche ein.
- Nur für die Tests: `pytest`.

## Starten

```sh
python servicedesk.py
```

Beim ersten Start legt das Programm `ticketsystem.db` mit den 53 Beispieltickets an.
Menüpunkt 9 setzt die Datenbank zurück, Menüpunkt 8 schreibt die Daten für die Präsentation
(`praesentation/generiert/daten.js`).

## Testen

```sh
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest
```

## Codex einrichten (jedes Teammitglied)

Jede:r nutzt das eigene ChatGPT-Konto. Codex ist laut OpenAI in allen ChatGPT-Plänen enthalten,
auch im kostenlosen Plan – dort mit kleinerem Nutzungslimit. Für die Live-Demo (zwei KI-Aufrufe)
reicht das.

1. Codex-CLI installieren (Anleitung im [Codex-README](https://github.com/openai/codex)):
   - Windows: Installer für PowerShell aus dem README
   - macOS: `brew install --cask codex`
   - mit Node.js: `npm install -g @openai/codex`
2. Einmal anmelden: `codex login` – der Browser öffnet sich, mit dem eigenen ChatGPT-Konto anmelden.
   Das Programm selbst fragt nie nach Zugangsdaten.
3. Ausprobieren: `python servicedesk.py` (Windows: `Demo starten.cmd`), Menüpunkt **2** mit `T-003`,
   dann Menüpunkt **4** mit `N-001` → Die Zeile muss `Vorschlag (Codex):` zeigen.
   Steht dort `Schlüsselwortsuche`, nennt die Zeile `Hinweis:` darüber den Grund.
4. Danach Menüpunkt **9**, damit die Ticketnummern wieder bei `N-001` beginnen.

**Modell nicht verfügbar?** Standard ist `gpt-6-luna`. Nennt der Hinweis das Modell, die
Umgebungsvariable `CODEX_MODELL` setzen – leer bedeutet: Codex nimmt das Standardmodell des Kontos.

```sh
set CODEX_MODELL=                    # Windows (Eingabeaufforderung), danach python servicedesk.py
CODEX_MODELL= python servicedesk.py  # macOS/Linux
```

**Daten:** Die Tickets sind ausgedacht und gehen ohne Namen, E-Mail und Telefonnummer an die KI –
trotzdem nie echte Kundendaten eintragen.

**Trefferquote neu messen** (nur bei Änderungen an Prompt, Modell oder Wissensartikeln):
Menüpunkt **7** mit `j` (53 KI-Aufrufe, dauert einige Minuten und kann das Limit des kostenlosen
Plans erreichen), danach **8** und `praesentation/generiert/daten.js` committen.
