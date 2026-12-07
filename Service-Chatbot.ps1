#requires -Version 7.0

$serviceRegeln = @(
    @{
        Muster = '\b(?:öffnungszeiten?|oeffnungszeiten?|sprechstunden?)\b|\bwann\b.*\b(?:geöffnet|geoeffnet|offen|erreichbar)\b'
        Antwort = 'Der Service-Desk ist montags bis freitags von 08:00 bis 16:00 Uhr erreichbar.'
    }
    @{
        Muster = '\b(?:ticketstatus|ticketstand|bearbeitungsstand)\b|(?=.*\btickets?\b)(?=.*\b(?:status|stand|nachsehen|verfolgen)\b)'
        Antwort = 'Den aktuellen Bearbeitungsstand finden Sie im Serviceportal unter „Meine Tickets“. Wählen Sie dort das gewünschte Ticket aus.'
    }
    @{
        Muster = '\b(?:urlaubsantragsformular|urlaubsformular)\b|(?=.*\b(?:urlaub|urlaubsantrag)\b)(?=.*\b(?:formular|beantragen|finden|finde|wo)\b)'
        Antwort = 'Das Urlaubsantragsformular finden Sie im Intranet unter „Personal“ → „Formulare“ → „Urlaubsantrag“.'
    }
    @{
        Muster = '\bpasswort(?:reset|rücksetzung|zurücksetzen)\b|(?=.*\b(?:passwort|kennwort)\b)(?=.*\b(?:vergessen|zurücksetzen|zuruecksetzen|reset)\b)'
        Antwort = 'Wählen Sie auf der Anmeldeseite „Passwort vergessen“ und folgen Sie den Anweisungen zur Identitätsprüfung.'
    }
    @{
        Muster = '\b(?:kontakt|kontaktieren|telefonnummer|hotline)\b|\bwie\b.*\b(?:erreiche|erreichen|erreichbar)\b'
        Antwort = 'Den Service-Desk erreichen Sie über „Hilfe und Kontakt“ im Intranet.'
    }
)

Write-Output 'Bot: Guten Tag! Ich helfe Ihnen bei internen Serviceanfragen. Mit „bye“ beenden Sie die Unterhaltung.'

while ($true) {
    $eingabe = Read-Host 'Sie'
    if ($null -eq $eingabe) {
        break
    }

    $woerter = [regex]::Matches($eingabe, '[\p{L}\p{M}\p{N}]+').Value
    $anfrage = ($woerter -join ' ').ToLowerInvariant()

    if ($anfrage -eq 'bye') {
        Write-Output 'Bot: Auf Wiedersehen!'
        break
    }

    $treffer = @($serviceRegeln | Where-Object { $anfrage -match $_.Muster })

    if ($treffer.Count -eq 1) {
        $antwort = $treffer[0].Antwort
    }
    elseif ($treffer.Count -gt 1) {
        $antwort = 'Ich habe mehrere Anliegen erkannt. Können Sie bitte jeweils eine Frage stellen? Bei komplexen Anliegen hilft der Service-Desk unter „Hilfe und Kontakt“ im Intranet.'
    }
    else {
        $antwort = 'Das habe ich leider nicht verstanden. Können Sie Ihre Frage bitte genauer formulieren? Bei komplexen Anliegen hilft der Service-Desk unter „Hilfe und Kontakt“ im Intranet.'
    }

    Write-Output "Bot: $antwort"
}
