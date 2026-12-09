# Live-Demo im Fachgespräch

Drehbuch für die Demo auf Folie „Live-Demo“ (etwa 5 Minuten). Die Demo zeigt den Weg eines Tickets
von der Erfassung bis zur Freigabe und belegt das Kriterium „per Demo zeigen, wie die KI an ein
Ticketsystem angebunden werden kann“.

**Rollen vorher festlegen:** Eine Person bedient den Rechner, eine erklärt, was passiert und wo es
im Code steht. Jeder Rechner, auf dem Codex eingerichtet ist (README, „Codex einrichten“), kann die
Demo zeigen – ein zweiter eingerichteter Rechner ist der beste Plan B.

## Am Tag davor

- [ ] Einmal komplett durchspielen, am besten im Schulnetz – Codex braucht Internet.
- [ ] Codex eingerichtet und angemeldet (README, „Codex einrichten“).
- [ ] Neuesten Stand holen: `git switch main` und `git pull`.
- [ ] Screenshots einer erfolgreichen Runde speichern (Plan C, falls Rechner oder Netz ausfallen).
- [ ] Laptop: Akku laden, Netzteil und Adapter für den Beamer einpacken.

## Direkt vor der Präsentation

- [ ] `Demo starten.cmd` doppelklicken (macOS: `python3 servicedesk.py`).
- [ ] Menüpunkt **9** – Datenbank neu aufbauen. Danach beginnen die neuen Tickets wieder bei `N-001`.
- [ ] Schrift im Terminal vergrößern (Strg + Mausrad), damit sie am Beamer lesbar ist.
- [ ] Zwei Fenster offen lassen: Browser mit der Präsentation, Terminal mit dem Menü. Wechseln mit Alt + Tab.
- [ ] Benachrichtigungen ausschalten (Teams, Mail, Updates).

## Ablauf

| # | Eingabe | Was zu sehen ist | Was wir sagen |
| --- | --- | --- | --- |
| 1 | **2**, dann `T-003` | Ticket `N-001` ist erfasst (Drucker, Ticket aus der Aufgabe) | „Ein Ticket kommt herein – hier eins aus der Aufgabe.“ |
| 2 | **4**, dann `N-001` | „An die KI gesendet“: Der Name in der Signatur ist durch `[Name]` ersetzt | „Datenschutz: Personendaten werden entfernt, **bevor** die KI das Ticket sieht.“ |
| 3 | (warten) | `Vorschlag (Codex):` mit Kategorie, Level, Priorität, Artikel und Entwurf | Wartezeit nutzen: „Der bereinigte Text geht mit dem System-Prompt an Codex, die Antwort wird automatisch geprüft.“ |
| 4 | **5**, dann `f` | Neuer Ticketstatus: `beantwortet` | „Human in the Loop: Ohne Freigabe geht nichts raus.“ |
| 5 | **3** | Monitoring erzeugt Ticket `N-002` (Mailserver SRV-MAIL fällt aus) | „Monitoring ist die zweite Ticketquelle – ganz ohne Kund:in.“ |
| 6 | **4**, dann `N-002` | Priorität **P1**, Eskalation „ja, an das Fachteam“ | „P1 eskaliert das Programm immer – auch wenn die KI es vergessen würde.“ |
| 7 | **5**, dann `f` | Neuer Ticketstatus: `an_fachteam` | „Der Service Desk bestätigt, das Fachteam übernimmt.“ |
| 8 | **6** | SLA-Einhaltung, FCR und CSAT im Terminal | „Das sind dieselben Zahlen wie auf unseren Folien.“ |

Schritt 7 ist optional, wenn die Zeit knapp wird. Die Trefferquote erscheint in Menüpunkt 6 erst nach
Menüpunkt 7 – der dauert einige Minuten und gehört deshalb nicht in die Live-Demo.

## Wenn etwas schiefgeht

| Problem | Reaktion |
| --- | --- |
| Statt `Vorschlag (Codex)` steht `Schlüsselwortsuche` | Die Zeile `Hinweis:` nennt den Grund. Weitermachen und sagen: „Genau dafür gibt es die Ersatzlösung – der Prozess läuft weiter.“ |
| Hinweis „Nutzungslimit erreicht“ | Weitermachen wie oben (Schlüsselwortsuche). Für die nächste Runde einen anderen eingerichteten Rechner nehmen. |
| Codex braucht sehr lange | Bis zu 90 Sekunden sind möglich; weiter erklären. Danach übernimmt automatisch die Schlüsselwortsuche. |
| Ticketnummern stimmen nicht (`N-003` statt `N-001`) | Egal – die angezeigte Nummer eingeben. Oder kurz Menüpunkt **9** und neu beginnen. |
| `Dieses Ticket ist nicht neu` | Das Ticket wurde schon vorbereitet. Mit Menüpunkt **1** die Liste anzeigen und ein Ticket mit Status `neu` wählen. |
| Programm startet nicht | Plan C: Screenshots zeigen. |

## Danach

- [ ] Menüpunkt **0** – Beenden.
- [ ] Nichts committen: `ticketsystem.db` ist absichtlich nicht im Git.
