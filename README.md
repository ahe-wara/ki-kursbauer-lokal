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

## So ist es aufgebaut

```mermaid
flowchart LR
  ANT["Anthropic<br/>Cloud"]
  subgraph PC["Ihr Rechner"]
    APP["Claude-App"]
    BR["Brücke"]
    subgraph KB["nur lokal erreichbar"]
      WEB["Moodle 5.1<br/>+ Kursbauer"]
      DB[("Datenbank")]
    end
  end
  ANT <--> APP
  APP -->|MCP| BR
  BR -->|Token| WEB
  WEB --> DB
```

- **Sie schreiben Claude**, was Sie brauchen. Claude baut den Kurs über die Brücke und das Kursbauer-Plugin direkt in Ihr
  lokales Moodle und legt Bau-Skripte und Papier-Arbeitsblätter im Arbeitsordner ab.
- **Das Moodle** besteht aus Webserver, PHP und Datenbank im Programmordner. Es läuft, solange das Fenster
  „KI-Kursbauer Lokal“ offen ist, und braucht keinen Server, keine Administratorrechte und kein Schulnetz. Braucht Claude
  Moodle und es läuft nicht, startet die Brücke es selbst.
- **Den Rechner verlässt** nur die Verbindung von Claude zu Anthropic (Ihre Nachrichten und das, was Claude dafür liest
  und schreibt). Das Moodle selbst ist von außen nicht erreichbar. Einzelheiten: [SICHERHEIT.md](SICHERHEIT.md).
- **Die Setup-Datei** baut GitHub automatisch aus diesem Repo: Bestandteile von den offiziellen Quellen mit Prüfsumme,
  Moodle vorinstalliert, beim ersten Start eigene Passwörter und ein eigener Token je Rechner.

## Klassenarbeiten mit KI korrigieren

Klassenarbeiten entstehen als Aufgaben, Antwortbogen und Lösung – gescannt werden nur die Antwortbögen.
Zum Korrigieren passt [Koreki](https://koreki.org) (vom selben Entwickler): liest Handschrift, vergleicht mit Ihrer Lösung
und schlägt Punkte vor, die Note vergeben Sie. Die Desktop-Version ist für den nicht-kommerziellen Einsatz kostenlos und
läuft auf Wunsch rein lokal. Der mitgelieferte **Koreki-Check** prüft vorher, ob sich Ihre Arbeit gut korrigieren lässt. Im lokalen Moodle ist das
Koreki-Plugin schon dabei: „Mit Koreki verbinden“ im Startfenster zeigt Adresse und Schlüssel für Koreki.

## Linux und Mac

Einen Installer gibt es nur für Windows. Mit etwas Technikerfahrung geht der Kursbauer aber auch unter Linux und macOS –
mit einem Moodle, das Sie schon haben (Schul-Moodle, eigener Server, Docker):

1. **Plugin ins Moodle:** `local_kikursbauer.zip` aus den [Releases](https://github.com/ahe-wara/ki-kursbauer-lokal/releases/latest)
   unter *Website-Administration › Plugins › Plugin installieren* hochladen (Moodle 4.5–5.1, beim Schul-Moodle macht das die
   Administration). Freischalten und Token holen: [paket/LIESMICH.md](paket/LIESMICH.md), Abschnitte 1 und 2.
2. **Arbeitsordner:** den Ordner `paket/` aus diesem Repo kopieren (*Code › Download ZIP*), z. B. nach `~/KI-Kursbauer`,
   und Claude Code darin starten.
3. **Claude anbinden** (Claude Code und Python 3 vorausgesetzt):
   ```bash
   claude mcp add kikursbauer --scope user -e MOODLE_URL=https://moodle.schule.de -e MOODLE_TOKEN=<token> -- python3 ~/KI-Kursbauer/tools/kikursbauer_mcp.py
   ```
   Claude Code neu starten und testen: „Liste meine Kursbereiche in Moodle auf.“

Was anders ist als unter Windows:
- Kurse bauen klappt vollständig. Gearbeitet wird mit **Claude Code** (Terminal oder VS Code).
- **Papier-Arbeitsblätter:** Die Word-Dateien entstehen mit `node build_unit.js <Kurs>/<Kürzel>` im Generator-Ordner.
  `build_all.py` (PDF und Seitenprüfung) braucht Microsoft Word und läuft deshalb nur unter Windows; PDFs lassen sich mit
  LibreOffice erzeugen (`soffice --headless --convert-to pdf *.docx`), das Layout kann leicht abweichen.
- Folien- und Kachelbilder brauchen Chrome oder Chromium; wird er nicht gefunden, den Pfad in `KB_BROWSER` bzw.
  `KACHEL_BROWSER` angeben.

Diese Wege werden nicht eigens getestet – Rückmeldungen gern als [Issue](https://github.com/ahe-wara/ki-kursbauer-lokal/issues).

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
Mitgelieferte fremde Software (Moodle, Kursbauer-Plugin, Koreki-Plugin, Tiles, MariaDB, Apache, PHP, Python, Node.js, PyMuPDF …)
behält ihre eigenen Lizenzen; die Übersicht steht in [installer/vorlagen/DRITTANBIETER.txt](installer/vorlagen/DRITTANBIETER.txt).

Erstellt mit Unterstützung von Claude (KI).
