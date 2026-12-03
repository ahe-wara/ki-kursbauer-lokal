# KI-Kursbauer Lokal

**Eigenes Moodle auf Ihrem Rechner – mit direkter Claude-Anbindung.**

Ein eigenes Moodle auf dem eigenen Rechner, in dem **Claude** (KI von Anthropic) komplette Kurse für Sie baut:
Kacheln mit Bild, Aufgaben, Info-Folien, Arbeitsaufträge, Selbsttests, Musterlösungen und passende
Papier-Arbeitsblätter als PDF. Gedacht für Lehrkräfte an beruflichen Schulen – ohne Vorkenntnisse.

> **Sicherheitsbedenken?** Lesen Sie zuerst [SICHERHEIT.md](SICHERHEIT.md): was das Programm auf Ihrem Rechner ändert,
> welche Verbindungen es aufbaut und welche Daten an Anthropic gehen.

## So kommen Sie dazu

1. **[KI-Kursbauer-Lokal-Setup.exe herunterladen](https://github.com/ahe-wara/ki-kursbauer-lokal/releases/latest/download/KI-Kursbauer-Lokal-Setup.exe)**
   (immer die neueste Version; alle Versionen unter [Releases](https://github.com/ahe-wara/ki-kursbauer-lokal/releases)).
2. Doppelklick → Weiter → Fertig. Keine Administratorrechte nötig. Warnt Windows („Der Computer wurde durch Windows
   geschützt“): „Weitere Informationen“ → „Trotzdem ausführen“ (die Datei ist nicht digital signiert).
3. Das Fenster „KI-Kursbauer Lokal“ erklärt die nächsten Schritte. Später finden Sie es über das Symbol **„KI-Kursbauer Lokal“** auf
   dem Desktop oder im Startmenü.

Sie brauchen dazu:
- Windows 10 oder 11 (64 Bit)
- die **Claude-App** mit eigenem Konto (Abo bei Anthropic)
- **Microsoft Word** für die PDF-Arbeitsblätter (der Kurs selbst geht auch ohne)

## Was in diesem Repo liegt

| Ordner | Inhalt |
|---|---|
| `.github/workflows/` | Automatischer Bau auf GitHub: jede Version wird dort aus diesem Quelltext gebaut und mit Herkunftsnachweis veröffentlicht |
| `installer/` | Bau des Windows-Installers: Downloads mit Prüfsummen, Startprogramm (C#), Einrichtungsskripte, Vorlagen. Anleitung: [installer/LIESMICH.md](installer/LIESMICH.md) |
| `paket/` | Der Arbeitsordner, den der Installer unter `Dokumente\KI-Kursbauer` anlegt: Anleitungen für Claude (Skills), Werkzeuge, Arbeitsblatt-Generator. Auch einzeln nutzbar für Schulen mit eigenem Moodle: [paket/LIESMICH.md](paket/LIESMICH.md) |
| `LIZENZ.txt` | Nutzungsbedingungen der eigenen Teile |

Das Moodle-Plugin **local_kikursbauer** hat ein eigenes Repo:
[ahe-wara/moodle-local_kikursbauer](https://github.com/ahe-wara/moodle-local_kikursbauer)
(Fork des Originals von [AndreasFranzSchweizer](https://github.com/AndreasFranzSchweizer/moodle-local_kikursbauer)).

## Lizenz

Die eigenen Teile (Skills, Werkzeuge, Startprogramm, Einrichtungsskripte, Anleitungen) stehen unter den
[Nutzungsbedingungen](LIZENZ.txt): frei für den Unterricht und die eigene Schule, unveränderte Weitergabe erlaubt,
veränderte Fassungen und kommerzielle Nutzung nur mit Zustimmung, Nutzung auf eigene Gefahr. Die PHP-Dateien, die in
Moodle laufen, stehen wie Moodle unter der GNU GPL 3.
Mitgelieferte fremde Software (Moodle, Kursbauer-Plugin, Tiles, MariaDB, Apache, PHP, Python, Node.js, PyMuPDF …)
behält ihre eigenen Lizenzen; die Übersicht steht in [installer/vorlagen/DRITTANBIETER.txt](installer/vorlagen/DRITTANBIETER.txt).

Erstellt mit Unterstützung von Claude (KI).
