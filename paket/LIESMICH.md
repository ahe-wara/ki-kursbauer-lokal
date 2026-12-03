# KI-Kursbauer – Moodle-Kurse mit Claude Code bauen

Mit diesem Paket baut Claude Code komplette Moodle-Kurse: Kurse, Abschnitte, Seiten, Bücher, Aufgaben, Tests (GIFT),
Glossare, Dateien, Ordner, H5P-Inhalte, Feedbacks, Bilder, Kachel-Icons und -fotos – dazu passende Papier-Arbeitsblätter
und Klassenarbeiten als Word/PDF.

## Inhalt

| Ordner/Datei | Wofür |
|---|---|
| `plugin/` | Admin-Leitfaden und Hinweis, woher das Moodle-Plugin `local_kikursbauer` (Moodle 4.5–5.1) kommt |
| `plugin/Admin-Leitfaden.html` | Anleitung für die Moodle-Administration (im Browser öffnen) |
| `tools/kikursbauer_mcp.py` | Brücke zwischen Claude Code und Moodle (nur Python 3, keine Zusatzpakete) |
| `tools/mb.py`, `folien.py`, `labor.py`, `zeichnen.py` | Helfer für Bau-Skripte: Moodle-Aufrufe und Vorlagen, Folien-Infobücher, JavaScript-Labore, eigene Grafiken |
| `tools/kachelbilder.py` | Bildkacheln für das Kursformat Tiles: Projektkachel mit Motiv, Lerneinheiten in derselben Farbe ohne Motiv |
| `.claude/skills/` | Skills `moodle-kurs`, `moodle-lerneinheit`, `arbeitsblatt-papier`, `klassenarbeit`, `kait-kurs` (nur KAIT-Kurse) |
| `arbeitsblaetter/generator/` | Generator für Papier-Arbeitsblätter und Klassenarbeiten (Node.js + Word) |
| `arbeitsblaetter/BEISPIEL/` | Muster für `anpassung.json` und eine erfundene Klassenarbeit (`ka.js`) |
| `CLAUDE.md` | Vorlage für die Projektanweisungen – Abschnitt „Umgebung“ ausfüllen |

Den ganzen Ordner als Projektordner verwenden und Claude Code darin starten.

## 1. Moodle-Administration (einmal)
1. *Website-Administration › Plugins › Plugin installieren* → `local_kikursbauer.zip` (siehe `plugin/LIESMICH.md`) hochladen, Aktualisierung
   bestätigen. Einstellung **„Nur eigener Kursbereich“** eingeschaltet lassen.
   Das Plugin legt selbst an: Dienst „KI-Kursbauer“, Recht `local/kikursbauer:use`, Systemrolle „KI-Kursbauer“.
2. *Allgemein › Erweiterte Funktionen › Webservices aktivieren* = an.
3. *Server › Webservices › Protokolle verwalten › REST* = an.
4. Kontrolle: *Plugins › Lokale Plugins › KI-Kursbauer* zeigt oben vier Häkchen.
5. Optional: Kursformat **Tiles** (format_tiles) für Kachelkurse.

## 2. Lehrkraft freischalten (pro Person)
- *Nutzer/innen › Rechte › Systemrollen zuweisen › KI-Kursbauer* → Person hinzufügen.
- Voraussetzung: Die Person ist in ihrem Kursbereich **Kursersteller/in**.
- Token holt sie sich selbst: *Profil › Einstellungen › Sicherheitsschlüssel › Dienst „KI-Kursbauer“*.

## 3. Claude Code einrichten (am eigenen Rechner)
Voraussetzung: Claude Code und Python 3. Im Projektordner einmal (Pfad und Adresse anpassen):

```bash
claude mcp add kikursbauer --scope user -e MOODLE_URL=https://moodle.schule.de -e MOODLE_TOKEN=<token> -- python C:/Pfad/zum/Paket/tools/kikursbauer_mcp.py
```

Danach Claude Code **neu starten** und testen: „Liste meine Kursbereiche in Moodle auf.“
`tools/mb.py` und der Arbeitsblatt-Generator nehmen Adresse und Token automatisch aus dieser Einrichtung.

## 4. Optional: Papier-Arbeitsblätter und Klassenarbeiten
- Node.js installieren, dann im Ordner `arbeitsblaetter/generator`: `npm install`
- Python-Paket PyMuPDF: `pip install pymupdf`; PDF-Umwandlung über Microsoft Word (Windows).
- Schullogo: `arbeitsblaetter/generator/assets/logo.png` (Platzhalter „Meine Schule“ – durch das eigene Logo ersetzen). Kürzel für die Fußzeile und Autor in `arbeitsblaetter/generator/schule.json` eintragen.
- Test: `node build_ka.js BEISPIEL/KA1` im Generator-Ordner erzeugt die Beispiel-Klassenarbeit.

## Was der Assistent darf
- Kurse im eigenen Kursbereich anlegen, dort Abschnitte und Aktivitäten anlegen und ändern, Inhalte lesen.
- **Nicht:** fremde Kursbereiche, Löschen, Teilnehmende/Abgaben/Bewertungen/Feedback-Antworten lesen,
  Tests mit Versuchen ändern, Feedbacks mit Antworten umbauen.
- Neue Kurse, Abschnitte und Aktivitäten entstehen **verborgen**; alle Aufrufe stehen im Log (Quelle „ws“).

Sperren: Systemrolle entziehen (Token sofort ungültig) oder Dienst „KI-Kursbauer“ deaktivieren.

## H5P
Claude baut H5P-Pakete ohne Bibliotheken. Moodle nimmt sie nur an, wenn die Inhaltstypen auf der Instanz **schon
installiert** sind (*Website-Administration › H5P › H5P-Inhaltstypen verwalten*). Claude fragt die Liste mit
`local_kikursbauer_site_info` ab.

## Sicherheit und Datenschutz
- Der Token ist ein Passwort: nicht in Chats, Screenshots oder geteilte Ordner. `~/.claude.json` enthält ihn im Klartext.
- Den Datenschutzbeauftragten vor dem Einsatz mit echten Kursen informieren.
- Inhalte werden zur Verarbeitung an Anthropic gesendet – keine Schülerdaten in Kurse, Dateien oder Prompts.
- Kurssicherungen für den Import **ohne Nutzerdaten** erstellen.

## Didaktische Regeln, die der Assistent einhält
- **Operatoren statt Fragen:** Aufgabenstellungen beginnen mit einem Operator (Nennen Sie, Erläutern Sie, Berechnen Sie,
  Beurteilen Sie …) und enthalten kein Fragezeichen – auch die Testfragen, einschließlich Multiple Choice.
- **Arbeitsblatt-Umfang:** 90 min höchstens 4 Seiten, 135 min höchstens 6; der Schreibplatz richtet sich nach der Aufgabe
  (2,5 Karozeilen je Teilaufgabe, bei Rechnungen 4). Passt es nicht, meldet der Generator es und schlägt Kürzungen vor.
Beides lässt sich in `.claude/skills/moodle-lerneinheit/SKILL.md` und `.claude/skills/arbeitsblatt-papier/SKILL.md` an die
eigene Schule anpassen.

## Stand
Plugin 1.2.0 (November 2026): dazu Aktivitätsabschluss über `update_module` und `create_course` mit `enablecompletion`.
Standard seit Dezember 2026: Info als Folienbuch mit PDF-Knöpfen (`einheit_pdfs()`), Bildkachel je Abschnitt (`kachel()`).
Skills und Generator (Oktober 2026): Operatoren-Pflicht, Seitenbudget fürs Arbeitsblatt, größerer Schreibplatz,
Karofelder dürfen umbrechen. Neu: Bildkacheln für Tiles (`tools/kachelbilder.py`, braucht PyMuPDF und Edge oder Chrome).
Erstellt mit Unterstützung von Claude (KI). Plugin-Code unter GNU GPL v3 oder später (wie Moodle).
