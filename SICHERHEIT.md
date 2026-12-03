# Sicherheit und Datenschutz

Diese Seite beschreibt, was KI-Kursbauer Lokal auf Ihrem Rechner tut. Jede Aussage lässt sich im Quelltext dieses Repos
nachprüfen – die Fundstellen stehen jeweils dabei.

## Das Wichtigste in drei Sätzen

1. Das Moodle läuft **nur auf Ihrem Rechner** und ist aus dem Netz nicht erreichbar.
2. Der Installer braucht **keine Administratorrechte** und ändert nichts an Windows selbst.
3. **Was Sie Claude schreiben und was Claude baut, geht an Anthropic.** Deshalb gehören keine Daten von Schülerinnen
   und Schülern in Kurse, Dateien oder Nachrichten an Claude.

## Was auf Ihrem Rechner landet

| Ort | Was | Bei der Deinstallation |
|---|---|---|
| `%LOCALAPPDATA%\Programs\KI-Kursbauer` | Programm: Apache, PHP, MariaDB, Moodle 5.1 mit Kursbauer-Plugin und Kursformat Tiles, Python, Node.js | wird gelöscht |
| `%LOCALAPPDATA%\KI-Kursbauer\daten` | Datenbank, Moodle-Dateien, Protokolle, `zugang.php` (Passwörter), `token.txt` | bleibt erhalten (Ihre Kurse) |
| `Dokumente\KI-Kursbauer` | Arbeitsordner für Claude: Anleitungen, Werkzeuge, Ihre Bau-Skripte und Arbeitsblätter | bleibt erhalten |
| Desktop und Startmenü | Verknüpfung „KI-Kursbauer Lokal“ | wird gelöscht |
| `~\.claude.json` und `%APPDATA%\Claude\claude_desktop_config.json` | ein Eintrag `kikursbauer` unter `mcpServers` (Adresse, Token, Pfad zur Brücke); vorher wird eine Sicherung `*.vor_kursbauer` angelegt | Eintrag wird entfernt, andere Einstellungen bleiben |

Keine Dienste, keine Autostart-Einträge, keine Treiber, keine Änderungen an der Windows-Firewall.
Quelltext: `installer/KI-Kursbauer.iss`, `installer/setup/claude_eintragen.py`, `installer/setup/claude_austragen.py`.

## Netzwerk

- **Webserver** hört nur auf `127.0.0.1:8642`, die **Datenbank** nur auf `127.0.0.1:3342`
  (`installer/vorlagen/httpd.conf`, `--bind-address` in `installer/starter/KI-Kursbauer.cs`). Andere Rechner im
  Schul- oder Heimnetz erreichen beides nicht; deshalb fragt die Windows-Firewall auch nicht nach.
- Moodle läuft nur, solange das Fenster „KI-Kursbauer Lokal“ offen (oder minimiert) ist. Schließen beendet Webserver und
  Datenbank.
- **Automatische Anmeldung:** „Moodle öffnen“ meldet Sie mit einem Einmal-Schlüssel an, der nur vom eigenen Rechner aus
  angenommen wird (`installer/vorlagen/kursbauer_start.php`).
- Moodle selbst: Update-Benachrichtigungen und automatische Updates sind ausgeschaltet, die Website ist als nicht
  öffentlich markiert (`installer/vorlagen/config.php`). Wie jedes Moodle kann es über geplante Aufgaben H5P-Inhaltstypen
  bei h5p.org abfragen.
- Verbindungen ins Internet baut ansonsten nur **Claude** auf (zu Anthropic) – das ist die Claude-App, die Sie selbst
  installiert haben, nicht KI-Kursbauer Lokal.

## Passwörter und Token

- Beim ersten Start erzeugt jeder Rechner **eigene** Passwörter (Datenbank, Moodle-Admin) und einen eigenen Token.
  In der Setup-Datei steckt kein Passwort, das auf allen Rechnern gleich wäre; das Datenbank-Konto `root` ist gesperrt
  (`installer/setup/ersteinrichtung.php`, `installer/bauen.py` → `root_sperren`).
- Der Token gehört zum Moodle-Admin **Ihres lokalen** Moodle. Er steht im Klartext in `token.txt` und in den beiden
  Claude-Einstellungsdateien – wie bei jedem MCP-Server. Diese Dateien nicht weitergeben.
- Fehlerprotokolle (`daten\logs`) enthalten keine Passwörter und dürfen zur Fehlersuche verschickt werden;
  `zugang.php` und `token.txt` nicht.

## Was Claude darf

Claude arbeitet über das Moodle-Plugin `local_kikursbauer` ([Quelltext](https://github.com/ahe-wara/moodle-local_kikursbauer)):
Kurse, Abschnitte und Aktivitäten anlegen und ändern, Dateien hochladen, Inhalte lesen. Das Plugin kann **nichts
löschen**. Teilnehmende, Abgaben und Bewertungen liest es nicht. Alle Aufrufe stehen im Moodle-Protokoll.

Was Claude darüber hinaus am Rechner tun darf (Dateien im Arbeitsordner schreiben, Skripte ausführen), entscheiden Sie in
der Claude-App: Sie fragt nach einer Erlaubnis, bevor sie etwas ausführt.

## Daten bei Anthropic

- Alles, was Claude für die Arbeit liest oder schreibt – Ihre Nachrichten, Kursinhalte, Ausschnitte aus Dateien im
  Arbeitsordner –, verarbeitet Anthropic nach seinen Bedingungen und Datenschutzhinweisen.
- **Keine personenbezogenen Daten** von Schülerinnen und Schülern oder Kolleginnen und Kollegen eingeben: keine Namen,
  Noten, Abgaben, Fotos. Alte Moodle-Kurse nur als Sicherung **ohne Nutzerdaten** verwenden.
- Bitte informieren Sie vor dem Einsatz Ihre Schulleitung bzw. die oder den Datenschutzbeauftragten Ihrer Schule.

## Woher die Bestandteile kommen

`installer/laden.py` lädt alle fremden Bestandteile von den offiziellen Quellen (moodle.org, php.net, mariadb.org,
python.org, apachelounge.com, GitHub) und prüft, wo die Anbieter das ermöglichen, Prüfsummen. Das Kursbauer-Plugin ist auf
einen festen Stand mit Prüfsumme festgelegt.

Die Setup-Datei unter [Releases](https://github.com/ahe-wara/ki-kursbauer-lokal/releases) baut **GitHub selbst** aus dem
Quelltext dieses Repos (`.github/workflows/installer.yml`), nicht ein privater Rechner. Jede Version trägt einen
Herkunftsnachweis von GitHub. Prüfen lässt er sich mit der GitHub-Kommandozeile:

```
gh attestation verify KI-Kursbauer-Lokal-Setup.exe --repo ahe-wara/ki-kursbauer-lokal
```

Dazu liegen bei jeder Version die SHA-256-Prüfsummen (`SHA256SUMS.txt`). Wer mag, baut die Setup-Datei selbst nach
(siehe `installer/LIESMICH.md`).

## Grenzen

- Prototyp, getestet auf wenigen Rechnern. Ohne Gewähr, siehe [LIZENZ.txt](LIZENZ.txt).
- Die Setup-Datei ist nicht digital signiert.
- Das lokale Moodle ist für die Kursvorbereitung gedacht, nicht für den Betrieb mit einer Klasse.

Fragen oder Funde zur Sicherheit bitte direkt an die Person, von der Sie KI-Kursbauer Lokal haben.
