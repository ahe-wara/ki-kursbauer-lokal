---
name: arbeitsblatt-papier
description: Erzeugt aus einer Moodle-Lerneinheit (Ordner `arbeitsblaetter/<Kurs>/<Kürzel>/`) Papier-Arbeitsblätter – pro Einheit Infoblatt, Arbeitsblatt, Arbeitsblatt-Lösung, Übung und Übungs-Lösung als Word und PDF. Verwenden, sobald Arbeitsblätter, Infoblätter, Übungsblätter oder Lösungsblätter für den Unterricht ohne Computerraum erstellt oder aktualisiert werden sollen.
---

# Papier-Arbeitsblätter aus Moodle erzeugen

Moodle bleibt die **einzige Quelle**. Der Generator in `arbeitsblaetter/generator/` holt die Inhalte, Papier-Besonderheiten
stehen nur in `arbeitsblaetter/<Kurs>/<Kürzel>/anpassung.json`. Nie Inhalte direkt in den Word-Dateien pflegen.

**Standard beim Bau einer Einheit:** `einheit_pdfs()` aus `tools/folien.py` erzeugt Infoblatt, Arbeitsblatt und Lösung und setzt die
PDF-Knöpfe in Info-Buch, Arbeitsauftrag und Musterlösung (Skill `moodle-lerneinheit`, „PDF-Knöpfe“). Dieser Skill beschreibt die
Feinarbeit am Papier (anpassung.json) – danach `einheit_pdfs()` erneut ausführen, damit Moodle die neuen PDFs bekommt.

**Einmalig einrichten** (entfällt beim Installer „KI-Kursbauer Lokal“, der Python, Node und die npm-Pakete mitbringt):
im Ordner `arbeitsblaetter/generator` `npm install`; Schullogo liegt als `assets/logo.png` bei (für eine andere Schule
durch ein eigenes PNG ersetzen, wird auf 54 px Höhe skaliert); in `schule.json` das Kürzel für den Fuß (z. B. Lehrkraft- oder Schulkürzel) und den Autor
für die Datei-Eigenschaften eintragen. Python mit PyMuPDF (`pip install pymupdf`), Microsoft Word für die PDF-Umwandlung.

**Ordner je Kurs:** `arbeitsblaetter/<Kurs>/<Kürzel>/`. Aufrufe immer mit Kurs davor: `python build_all.py KURS/A1`.
Bildpfade in `anpassung.json` sind relativ zum Einheitsordner, also `../../../konzept/<Kurs>/bilder/…`.
Muster: `arbeitsblaetter/BEISPIEL/A1/anpassung.json`.

## Ergebnis pro Einheit
`arbeitsblaetter/<Kurs>/<Kürzel>/<Kürzel> <Titel> - Infoblatt | - Arbeitsblatt | - Arbeitsblatt - Lösung | - Übung | - Übung - Lösung`
jeweils `.docx` und `.pdf`.

| Blatt | Quelle in Moodle |
|---|---|
| Infoblatt | Info-Seite(n) + QR-Codes „Weiterführende Informationen“ |
| Arbeitsblatt: Einleitung → Erarbeitung | Problemstellung der Aufgabe (bzw. Text aus anpassung.json) → Arbeitsauftrag |
| Arbeitsblatt – Lösung | Musterlösung (rot, im Rahmen) |
| Übung / Übung – Lösung | Selbsttest-Fragen (GIFT) mit Richtig-Antworten und Feedback |

## Ablauf (Befehle im Ordner `arbeitsblaetter/generator`)
1. **GIFT ablegen:** Selbsttest-Fragen als `arbeitsblaetter/<Kurs>/<Kürzel>/selbsttest.gift` speichern. Die Schnittstelle liefert
   keine Fragetexte – Quelle sind die Bau-Skripte (`python gift_aus_bauskript.py <bauskript.py> A1 A2`, führt das Skript ohne
   Moodle-Zugriff aus). Fehlt das Bau-Skript, die Lehrkraft bitten, den Test in Moodle als GIFT zu exportieren.
2. **Exportieren:** `set MOODLE_COURSE=<Kurs-ID>`, dann `python export_unit.py <Kurs>/<Kürzel> <Abschnittsnummer>` → `quelle.json`
   (Aufgabe, Info, Arbeitsauftrag, Musterlösung, Links, Quellenzeile). Automatisch dabei:
   - **Bilder** (`<figure>`) samt Bildunterschrift/Quelle → `bilder/moodle/`. Der Webservice liefert Bilder aus Seiten nicht aus,
     daher wird die lokale Datei gleichen Namens unter `konzept/` gesucht („Bild nicht gefunden“ im Log beachten).
   - **Kompendium-Kasten** („🔗 Weiterlesen“) → `weiterlesen` → QR-Codes auf dem Infoblatt.
3. **Prüfen und `anpassung.json` schreiben:**
   - **Erarbeitung muss mit dem Infoblatt lösbar sein.** Fehlt Wissen, kommt ein Link als QR-Code ins Infoblatt (`info.links`),
     nicht in die Aufgabe. Für QR-Links bevorzugt **Elektronik-Kompendium**, Bilder nur nach
     `.claude/skills/moodle-kurs/quellenpool.md`.
   - Aufgabentexte ohne Moodle- oder Online-Bezug umformulieren (`aufgaben.<Nr>.text`): keine „Abgabe“, keine Links im Text,
     Simulationen „über den QR-Code auf dem Infoblatt“.
   - Wird eine Abbildung vorausgesetzt, die es nicht gibt: einfache **eigene Grafik** mit PyMuPDF zeichnen und als
     `aufgaben.<Nr>.bild` einbinden. **Keine Buchscans und keine Händlerfotos.**
   - Bilder im Infoblatt über `info.bilder` (Platzhaltertext → Datei, Unterschrift, Quelle als Fußnote).
   - `einleitung.text` und `einleitung.bild` für die Kundensituation.
   - Nicht papiertaugliche Aufgaben (LearningApp, Screenshot/Foto abgeben, „recherchieren“): umformulieren (Skizze statt Foto,
     QR-Code, „im Infoblatt“) oder durch eine kleine Papieraufgabe **aus dem Infoblatt-Inhalt** ersetzen – dann mit
     `aufgaben.<Nr>.loesung` (Liste von Zeilen, `**fett**`) die Lösung mitgeben.
   - Unpassende Moodle-Bilder weglassen: `"bilder_weglassen": ["dateiname.png"]`.
   - Kästchenzeilen (`rasterzeilen`) nur für Skizzen/Diagramme oder offensichtlich falsche Automatik setzen und **eher knapp**
     (Skizze 7, Diagramm 12) – zu große Grundwerte erzwingen Seitenumbrüche mit Weißraum, das Auffüllen macht den Rest.
4. **Bauen:** `python build_all.py <Kurs>/<Kürzel>` – erzeugt alle Dateien, wandelt mit Word in PDF um und füllt in bis zu drei
   Runden freien Platz am Seitenende mit Zusatzzeilen auf (Seitenzahl bleibt gleich).
5. **Ansehen, bevor es an die Lehrkraft geht:** `python vorschau.py <Kurs>/<Kürzel>` (im Ordner `arbeitsblaetter`) → Kontaktbögen in
   `_vorschau/`, jede Seite ansehen – Umbrüche (Aufgabe und Antwortfeld zusammen), leere Flächen, fehlende Bilder,
   Antwortoptionen mit Formeln vollständig, Dezimalkommas, Lösungen vollständig.
6. **Im Kurs verlinken:** Seite „🖨️ Arbeitsblätter <K> (PDF)“ mit Infoblatt, Arbeitsblatt und Übung **direkt unter dem
   Arbeitsauftrag**; die Lösungsblätter oben in die verborgene Musterlösung (Upload mit `upload()` aus `tools/mb.py`,
   gleichnamige Dateien werden überschrieben).

## Operatoren statt Fragen
Aufgabentexte auf Papier (auch die umformulierten in `anpassung.json`) und die Übungsaufgaben aus dem Selbsttest beginnen mit
einem **Operator**, nie mit einer Frage – kein Fragezeichen in einer Aufgabenstellung. Liste und Beispiele im Skill
`moodle-lerneinheit`, Abschnitt „2a Operatoren statt Fragen“.

## Schreibplatz und Seitenbudget
- **Karofeld = Schreibplatz:** eine Karozeile ist 5 mm hoch. Grundwert je Teilaufgabe 2,5 Zeilen, bei Rechnungen 4
  (`rowsFor()` in `build_unit.js`); mit `rasterzeilen` in der `anpassung.json` je Aufgabe überschreibbar, `0` lässt das Feld weg.
- **Seitenbudget:** Ein Arbeitsblatt für 90 min hat höchstens 4 Seiten, für 135 min höchstens 6. `build_all.py` rechnet das aus
  `minuten` der Einheit (22,5 min je Seite), `"seiten": 5` in der `anpassung.json` überschreibt es, `0` schaltet es ab.
  Reicht der Platz nicht, meldet das Skript „Der Inhalt allein braucht X Seiten“.
- **Kürzen in dieser Reihenfolge**, wenn das Budget überschritten wird: Abbildung kleiner (`bildbreite`), großes Karofeld durch
  eine kompakte Ausfülltabelle ersetzen (`tabelle`), `rasterzeilen` senken, Teilfragen zusammenfassen, zuletzt eine Aufgabe nur
  auf Papier weglassen (`"weg": true` – sie bleibt im Kurs). Kürzungen an Aufgaben vorher mit der Lehrkraft abstimmen.
- Der Auffüller verteilt den Rest der Seite auf die Felder (höchstens 16 Zusatzzeilen je Feld) und hält dabei das Budget ein.

## Layout-Regeln (in `layout.js` umgesetzt)
- Kopf: „Berufsfachliche Kompetenz | Datum/Name/Fach | Schullogo“, Linie, danach deutlicher Abstand; alle drei Spalten
  vertikal zentriert, Datum/Name/Fach mit Schreiblinie; Blattart (INFOBLATT …) in der Titelzelle über dem Titel, Zeit-Kasten daneben.
- Aufgaben: „A1 | Titel“ mit dunkelblauem Balken links, Aufgabentext blau, Minuten rechts; Aufgabe und Feld bleiben zusammen.
- „Material:“ als normale Textzeile, **kein Kasten**.
- Kästchenfelder: je Teilaufgabe 2 Zeilen, bei Rechnungen 3; Rechenweg-Felder in der Übung nach Rechenschritten
  (mindestens 6 Zeilen); danach Auffüllen durch `build_all.py`.
- Lösungen rot im grauen Rahmen, Formeln statt GIFT-Umschreibungen („W = F · s“), Ergebnis mit Einheit.
- Tabellen: blauer Kopf, hellblaue Zeilen. Merke-Kasten nur im Infoblatt.
- Fuß: „<Kürzel aus schule.json> · mit KI-Unterstützung erstellt, von der Lehrkraft geprüft | Seite x von y“ (KI-Hinweis klein,
  freiwillig nach Art. 50 KI-VO). Quellen („Aufgaben in Anlehnung an …“, Bildlizenzen) als Fußnote.
- Übung: Antwortreihenfolge rotiert (richtige Antwort nicht immer a), Zuordnungen mit Buchstaben, Dezimalkomma.

## Technik
- Node (`docx`, `qrcode`), Python mit PyMuPDF, Microsoft Word über `to_pdf.ps1` (Windows).
- Moodle-Zugriff über `tools/mb.py` (Adresse und Token wie beim MCP-Server „kikursbauer“, Token nie ausgeben).
- Neue Layout-Bausteine immer in `layout.js`, einheitsspezifisches nur in `anpassung.json`.
- **Tiefstellung:** In `anpassung.json` und in GIFT-Texten `K_{PR}` oder `K<sub>PR</sub>` schreiben – der Generator setzt es tief.
  Nach dem Bau die PDFs nach übrig gebliebenem `_{` oder `<sub>` durchsuchen.
- **Auto-Füller:** höchstens 12 Zusatz-Kästchenzeilen je Feld; ein Feld wächst nicht mehr, wenn die Seitenzahl dadurch steigt.
- **Bilder:** je Aufgabe nur **ein** Bild über `anpassung.json` (mehrere Kurven → eine Grafik mit Feldern). Bilder, die schon im
  Moodle-Arbeitsauftrag stehen, **nicht** zusätzlich eintragen – sonst rutschen sie ans Aufgabenende; `bildbreite` wirkt trotzdem.
- **Word-Falle:** Ist ein Ziel-PDF geöffnet, bricht `to_pdf.ps1` mit einer COMException ab – Datei schließen und neu starten.

## Optionen in anpassung.json
- `"nur": ["Arbeitsblatt"]` – nur diese Blätter schreiben; `build_all.py` füllt dann nur diese auf.
- `"material": "…"` – eigene Material-Zeile statt „mit Hilfe des Infoblatts …“.
- `aufgaben.<Nr>.tabelle: {kopf, zeilen, breiten (Anteile), hoehe (twip, z. B. 480)}` – eigene **Ausfülltabelle** statt der
  Moodle-Tabelle, leere Zellen zum Schreiben; `rasterzeilen: 0` lässt das Kästchenfeld weg.
- `aufgaben.<Nr>.ohne_tabelle: true`: Ausfülltabelle aus Moodle weglassen, Zuordnung als a)–h) im Text.
- `<pre>`-Blöcke (Telegramme, Code) übernimmt der Generator als Consolas-Zeilen; in `text` als `[["      00 01 …", {"code": true, "b": true}]]`.
- `einleitung.bild_unten` (+ `bild_unten_breite`): großes Bild in voller Breite unter der Einleitung.
- Aufzählungen (`<ol>`/`<ul>`) in Aufgaben und Musterlösungen werden als a), b) … bzw. • übernommen.
- GIFT mit Rückmeldung pro Antwort (`=Antwort#Feedback`) wird getrennt; die Rückmeldung der richtigen Antwort erscheint als
  Erklärung in der Übungs-Lösung.

## Interaktive Seiten und Folienbücher
- Interaktive Elemente (`<div class='nolink'>…<script>…</script></div>`) werden beim Export entfernt. Auf Papier stattdessen ein
  **statisches Diagramm** (große Schrift ≥ 20 px, auf die Aussage zugeschnitten, Vergleichskurve gestrichelt, Kurven direkt
  beschriften – Blätter werden oft schwarz-weiß kopiert) und die Aufgabe auf „Lesen Sie aus Abb. 1 ab …“ umstellen.
- **Info als Folienbuch:** Buchkapitel sind über den Webservice nicht lesbar – die Druckfassung entsteht deshalb im Bau-Skript.
  (Liegt `arbeitsblaetter/<Kurs>/<Kürzel>/info_folien.html` vor, baut `export_unit.py` das Infoblatt als Text daraus.)
  Als **Folien-Handout** (empfohlen): `einheit_folien()` aus `tools/folien.py` schreibt
  `folien.html` → `python folien_bilder.py <Kurs>/<Kürzel>` (Chrome/Edge headless → PNG je Folie) → `build_all.py`. Das gedruckte
  Infoblatt zeigt die Folien wie in Moodle, ohne Notizlinien. Grafiken für Folien mit Schrift ≥ 18 px zeichnen.
