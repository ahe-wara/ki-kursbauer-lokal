---
name: moodle-kurs
description: Ablauf für einen kompletten Moodle-Kurs (berufliche Schule) – vom alten Kurs (.mbz) oder Material über Bestandsaufnahme, abgestimmtes Konzept, Kursgerüst im Kachelformat, Kursfahrplan, Projekte und Lerneinheiten bis zu Bildern, Quellen, Kachel-Icons und Abschluss-Check. Verwenden, sobald ein neuer Kurs angelegt, ein bestehender Kurs modernisiert oder ein ganzes Projekt/Lernfeld ergänzt werden soll. Für die einzelne Einheit gilt zusätzlich der Skill moodle-lerneinheit, für Papierblätter arbeitsblatt-papier.
---

# Moodle-Kurs bauen (Gesamtablauf)

Dieser Skill regelt den **Kurs als Ganzes**. Jede einzelne Lerneinheit wird mit dem Skill **`moodle-lerneinheit`** gebaut
(feste Vorlagen), Papier-Arbeitsblätter mit **`arbeitsblatt-papier`**. Moodle-Zugriff über das Plugin **local_kikursbauer**
(MCP-Server „kikursbauer“ bzw. `tools/mb.py` in Bau-Skripten).

## Ablage
Pro Kurs ein Ordner, gleiche Kürzel in beiden Bäumen:
`konzept/<Kurs>/` mit `Bestandsaufnahme.md`, `Konzept.md`, `Pruefprotokoll.md`, `bauskripte/`, `bilder/`
· `arbeitsblaetter/<Kurs>/<Kürzel>/` für die Papierblätter · Kursübergreifendes nach `konzept/allgemein/`.
Skills, `tools/` und `arbeitsblaetter/generator/` gelten für alle Kurse und liegen nie in einem Kursordner.

## Grundregeln
- **Operatoren statt Fragen:** Jede Aufgabenstellung beginnt mit einem Operator (Nennen Sie, Erläutern Sie, Berechnen Sie,
  Beurteilen Sie …), kein Fragezeichen – auch nicht in Selbsttest-Fragen und Multiple-Choice-Stämmen. Liste und Muster im Skill
  `moodle-lerneinheit`, Abschnitt „2a Operatoren statt Fragen“.
- Anrede **„Sie“**. Token nie ausgeben. **Vor jedem Löschen in Moodle nachfragen** (das Plugin kann ohnehin nicht löschen).
  Originalkurs nie verändern.
- **Inhalt, Menge und Komplexität wie im Original** der Lehrkraft – kürzen ja, neue Themen nur auf Wunsch.
  Zeitangaben sind Obergrenzen (Richtwerte im Skill moodle-lerneinheit). Lieber zu wenig als zu viel.
- Szenarien müssen **technisch plausibel** sein (Beispiel: Fernwartung per SSH-Tunnel nur im selben Firmennetz, sonst
  bräuchte es öffentliche IP/VPN). Vor dem Bauen kurz selbst gegenprüfen.
- Schülerinnen und Schüler arbeiten selbstständig am Rechner (SOL); Musterlösungen **verborgen**, die Lehrkraft blendet ein.
- **Sensible Inhalte nicht übernehmen:** API-Keys, Zugangsdaten, Passwörter, Token-Links, interne Links (SharePoint, OneDrive),
  personenbezogene Daten in Screenshots (schwärzen). Stattdessen Platzhalter und der Lehrkraft melden.
- Nichts als erledigt melden, was nicht per Abfrage bestätigt ist.
- Neue Kurse, Abschnitte und Aktivitäten legt das Plugin **verborgen** an – zum Schluss gezielt einblenden.

## Phase 1 – Import und Bestandsaufnahme
1. Sicherung (`.mbz` in `import/`) ins Scratchpad entpacken: `tar --force-local -xzf <datei>.mbz`
   (Struktur: `moodle_backup.xml`, `sections/`, `activities/`, Dateien über `files.xml`). Nutzerdaten nicht auswerten.
2. Übersicht in `konzept/<Kurs>/Bestandsaufnahme.md`: Abschnitte, Aktivitäten, PDFs mit Kurzinhalt, gut/veraltet,
   Doppelungen, Rechenfehler in Lösungen (nachrechnen!).
3. Der Lehrkraft zeigen, **nicht weiterbauen**.

## Phase 2 – Konzept abstimmen (vor dem Bauen)
- Struktur in **Projekte mit Kundenauftrag** (fiktive Firma, durchgehende Lernsituation) → Lerneinheiten mit Kürzel
  (A1, A2 …) und Minuten (45/90/135).
- Rückfragen gebündelt stellen (AskUserQuestion): Stundenumfang, was bleibt/entfällt, Reihenfolge, Sonderfälle
  (z. B. externe Erarbeitungsquelle wie Cisco NetAcad als Link-Karte statt eigenem Buch).
- Entscheidungen in die Bestandsaufnahme schreiben. Große Kurse **projektweise bauen und Feedback holen**.

## Phase 3 – Kursgerüst
- Kurs mit `local_kikursbauer_create_course` im eigenen Kursbereich anlegen, **format `tiles`** (falls installiert, sonst `topics`).
- Bau-Skripte in Python mit `tools/mb.py`: `set MOODLE_COURSE=<id>`, dann `sys.path.insert(0, 'tools'); from mb import *`.
  Bau-Skripte nach `konzept/<Kurs>/bauskripte/` – **allgemeine Hilfsfunktionen gehören nach `tools/`** (`mb.py` Grundlagen,
  `folien.py` Folien-Infobücher, `labor.py` interaktive Labore, `zeichnen.py` Grafiken). Bau-Skripte schreibt Claude je Kurs neu;
  sie sind wiederholbar (`add()` legt nichts doppelt an, `update()` überschreibt) und dienen zugleich als Quelle für GIFT und Papier.
- Abschnittsplan: 0 Allgemeines · 1 Start (z. B. Mathe-Basics) · je Projekt ein Projekt-Abschnitt (nur Beschreibung
  „🏭 Kundenauftrag“) gefolgt von seinen Lerneinheits-Abschnitten. Namen kurz = Kacheltitel („A2 PC-Hardware konfigurieren“).
- Wird später etwas eingefügt, verschieben sich alle Abschnittsnummern → vorher Stand sichern, danach CLAUDE.md anpassen.

## Phase 4 – Abschnitt 0
- **Kursfahrplan** (label) mit `fahrplan()` aus `tools/mb.py`: Schrittfolge als Etiketten, Start-Balken, eine
  **Bootstrap-Karte pro Projekt** (farbiger Rand, Symbol, Kunde, Einheiten mit Minuten), Kasten „💡 Gut zu wissen“.
  Keine breiten Tabellen. Projektfarben z. B. A #2e5597, B #16a085, C #d35400, D #b7950b, E #8e44ad.
- **Keine zentrale Quellenseite.** Nur eine kleine graue Fußzeile im Kursfahrplan (`rechte=` in `fahrplan()`):
  § 60a UrhG, keine Weitergabe, fremde Quellen direkt an Aufgabe/Bild, **KI-Hinweis** („mit KI-Unterstützung erstellt,
  von der Lehrkraft geprüft und verantwortet“). KI-Bilder zusätzlich in der Bildunterschrift kennzeichnen („erstellt mit …“).
  Für den Kurs ein `konzept/<Kurs>/Pruefprotokoll.md` anlegen (eine Zeile pro Einheit, die Lehrkraft trägt das Prüfdatum ein) –
  das ist der Nachweis für die Ausnahme „menschlich geprüft“ nach Art. 50 Abs. 4 KI-VO.
- Optional später: Glossar (`add_glossary_entries`), Formelsammlung.

## Phase 5 – Projekte und Lerneinheiten
- Pro Einheit Skill **`moodle-lerneinheit`** (Aufgabe → Info → [Unterlagen] → Arbeitsauftrag → Abgabe → Selbsttest →
  Musterlösung verborgen); Helfer `unit()`, `aufgabe()`, `aa()` in `tools/mb.py`.
- **GIFT-Text jedes Selbsttests zusätzlich als Datei ablegen** (`arbeitsblaetter/<Kurs>/<Kürzel>/selbsttest.gift`) – die
  Schnittstelle kann Fragen nicht zurücklesen, die Papier-Übungen brauchen sie.
- Nach jedem Projekt: `core_course_get_contents` prüfen, cmids in CLAUDE.md, Lehrkraft Stichproben prüfen lassen.

## Phase 6 – Aufhübschen (erst wenn alle Projekte stehen)
**Quellen und Bilder: immer zuerst [quellenpool.md](quellenpool.md) lesen** – Elektronik-Kompendium als bevorzugte
Fachquelle (verlinken, eigene Worte), Bilder von Wikimedia Commons oder eigene Grafik. Das gilt schon beim Schreiben der
Info-Folien in Phase 5.

**Bilder und Urheberrecht**
- Kandidaten aus der Sicherung nach `konzept/<Kurs>/bilder/` ziehen (zuschneiden, verkleinern), Herkunft vermuten.
- Die Lehrkraft **nur bei unsicheren Fällen fragen** (AskUserQuestion, gebündelt) – keine lange Freigabeliste.
- Nicht verwenden: **Buchscans, Händler-/Stockfotos**. Ersatz: Wikimedia Commons (API, Lizenz aus `extmetadata`, in
  `konzept/<Kurs>/bilder/ersatz/lizenzen.json`) oder einfache eigene Grafik (PyMuPDF).
- Hochladen mit `upload()`/`figure()` in **dieselbe Aktivität bzw. dasselbe Buchkapitel**; Bildunterschrift mit `cc()`.
- **Transparente PNGs mit `weisser_grund()` umwandeln** und jedes Bild vor dem Hochladen einmal ansehen.
- **Eigene Grafiken** mit `tools/zeichnen.py`: jeden Text über `svg_text()` bzw. `Bild.text()` ausgeben und Indizes als Markup
  `K_{PR}` schreiben – das setzt sie echt tief. Keine Unicode-Tiefstellungen. Nach dem Zeichnen jede Grafik ansehen.
  Geänderte Grafiken mit gleichem Dateinamen neu hochladen (`upload_file` überschreibt).
- **Diagramme mit Kennwerten** (z. B. Sprungantwort): Bezugslinien einzeichnen (Anfangs- und Endwert), Hilfslinien enden auf ihnen,
  Schnittpunkte markieren, Größen zwischen den Schnittpunkten bemaßen.
- Quellen **dezent vor Ort**: Bildquelle in der Bildunterschrift, „📚 Aufgaben in Anlehnung an: …“ am Ende des
  Arbeitsauftrags, „🤖 … mit KI erstellt“ an der betroffenen Stelle.

**Kachel-Icons** – `set_icons({nr: icon})` (nutzt `format_tiles_set_image`; `formatoptions` wirkt bei Tiles nicht):
Start `list-ol`, Projekte mit passendem Standard-Icon (z. B. `television`, `id-card-o`, `wrench`, `flash`, `smile-o`),
Lerneinheiten pro Projekt `number_1`, `number_2` … (bis 20). Tiles kennt nur eine feste Icon-Liste (Font Awesome 4):
`server`, `database`, `cogs`, `cog`, `fire`, `graduation-cap`, `shield`, `lock`, `thermometer-half`, `medkit`, `wifi`, `rss`,
`signal`, `cloud` gibt es **nicht** (invalidparameter); bewährt: `comments-o`, `laptop`, `rocket`, `key`, `globe`, `wrench`.
**Kachelfotos** statt Icons: `upload(pfad, courseid=…, section=…, tilephoto=True)` (Bild ca. 360 px breit).

**Bildkacheln (Standard, gleich beim Anlegen jedes Abschnitts – nicht erst beim Aufhübschen):** `kachel(plakette, section, farbe,
motiv)` aus `tools/kachelbilder.py` zeichnet die Kachel und setzt sie als Kachelfoto (eigene Grafiken, keine Lizenzfragen).
Danach den Kontaktbogen (`kontaktbogen()`) der Lehrkraft zeigen; Änderungswünsche einfach neu setzen. Icons (unten) nur, wenn die
Lehrkraft das ausdrücklich will.
Farbe je Projekt fest (`farbe()` aus `tools/folien.py`), Motiv passend zum Thema (für Elektrotechnik `ladung`, `blitz`, `chip`).
- **Projekt-Abschnitt:** Farbverlauf in der Projektfarbe + dezente Leiterbahnen + weißes Linien-Motiv zum Kundenauftrag + Buchstabe
  als Plakette (Motive: `pc`, `shop`, `chip`, `kamera`, `roboter`, `chat`, `mathe`, `schloss`, `netzwerk`, `server`, `wolke`,
  `blitz`, `ladung` oder eigener SVG-Schnipsel).
- **Kurs ohne Projekte** (nur Lerneinheiten): jede Einheit mit Motiv, alle in einer Kursfarbe.
- **Lerneinheiten:** derselbe Hintergrund in der Projektfarbe **ohne Motiv** (`motiv=None`), Kürzel in der Plakette („A2“).
- **Start-Abschnitt** (z. B. Grundlagen): eigenes Motiv in neutraler Farbe, kurze Plakette („MB“).
- Oberes Drittel bleibt ruhig (dort steht der Kacheltitel). Erst den Kontaktbogen zeigen, dann hochladen; Kachelfotos ersetzen die Icons.
- Rendern über Edge oder Chrome im Headless-Modus (Pfad notfalls in `KACHEL_BROWSER`), dazu PyMuPDF; keine doppelten SVG-Attribute.
- Schnell per Kommandozeile: `python tools/kachelbilder.py konzept/<Kurs>/bilder/kacheln A=pc:#2e5597@2 A1=-:#2e5597@3 … --moodle`
  (`-` = ohne Motiv; ohne `--moodle` nur Bilder und Kontaktbogen).

**Projektkachel mit freiem Lösungsweg:** Theorie vorher schlank in einer Einheit, dann eine Kachel mit Lastenheft (Muss/Kann),
Testdaten, Testplan und „Bausteinen“ im Buch Projektunterlagen; Arbeitsauftrag als Meilensteine mit Stufen 🟢 Basis / 🔵 Standard /
🟣 Profi statt Schritt-für-Schritt-Anleitung.
**Benotete Projektkachel:** keine Stufen, Einzelarbeit, möglichst am **eigenen Ausbildungsbetrieb** (sonst gleiche Abgaben) – dann
Einverständnis-Vorlage und Datenschutzregeln (§ 13 BBiG, keine IPs/Namen/Passwörter). Anforderungen sichtbar im Buch;
**Bewertungsmaßstab nur als Datei in `konzept/`, nie in Moodle** (auch nicht verborgen). Statt Musterlösung eine verborgene Seite
„🔒 Hinweise für die Lehrkraft“.

## Phase 7 – Abschluss-Check
- **Keine doppelten Aktivitätsnamen im Kurs** (sonst verlinkt der Autolink-Filter falsch, z. B. mehrere „📂 Projektunterlagen Firma“);
  Bücher heißen „📂 Projektunterlagen A1 – Firma“. `add()` in `tools/mb.py` bricht bei doppelten Namen ab.
- **Formelzeichen-Check:** Bau-Skripte und `anpassung.json` nach Indizes ohne Tiefstellung durchsuchen – im HTML muss `<sub>` stehen,
  in Grafiken `_{…}`.
- Alle Abschnitte sichtbar, Musterlösungen verborgen, keine Platzhalter „BILD HIER“/„DATEIEN HIER“ übrig (per Suche im
  HTML) – offene Platzhalter der Lehrkraft auflisten.
- Die Lehrkraft bitten, Kacheln, Karten und JS-Elemente im Browser kurz zu prüfen.
- CLAUDE.md: Kursstand mit Abschnitten und cmids, offene Punkte. Neue Wünsche, die für alle Kurse gelten,
  **in diesen Skill oder moodle-lerneinheit eintragen** – nicht nur in CLAUDE.md.
- Papierfassung: Infoblatt, Arbeitsblatt und Lösung entstehen schon beim Bau jeder Einheit als PDF-Knöpfe
  (`einheit_pdfs()`, Skill `moodle-lerneinheit`). Prüfen, dass jede Einheit sie hat. Übungsblätter nur auf Wunsch.
