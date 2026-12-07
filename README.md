# IT Solutions GmbH – Service-Chatbot

- [Chatbot-Aufgaben](Chatbot-Aufgaben.html) enthält die Programmablaufpläne und die Bedienung.
- [Phase 2 – Kurznotizen](Phase%202%20-%20Kurznotizen.pdf) beschreibt den Soll-Prozess mit EPK, SLA und Wirtschaftlichkeit.
- [Phase 3 – KI im Support](Phase%203%20-%20KI%20im%20Support.pdf) beschreibt die geplante Ticketanbindung, drei Beispielprompts und die Qualitätskontrolle.

## Demo starten

Unter Windows startet [Chatbot starten.cmd](Chatbot%20starten.cmd) die [Python-Version](Service-Chatbot.py). Die Demo nutzt die angemeldete Codex-CLI zur Themenzuordnung und gibt vorbereitete Antworten aus. Für die Demo bitte Beispieldaten verwenden.

`Bot (Codex)` bestätigt eine erfolgreiche KI-Zuordnung. Bei `Bot (Schlüsselwortsuche)` nennt die Zeile darüber den Grund für den lokalen Ersatz. Fehlt die Anmeldung, melde dich in der Codex-Erweiterung für VS Code oder per `codex login` an.

Die regelbasierte [PowerShell-Version](Service-Chatbot.ps1) lässt sich mit PowerShell 7 starten und verarbeitet die Demo-Anfragen lokal.
