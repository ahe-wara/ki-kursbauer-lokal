---
name: moodle-lerneinheit
description: Baut oder überarbeitet eine Lerneinheit (Moodle-Abschnitt) im einheitlichen Kursdesign dieses Projekts – feste Reihenfolge, feste HTML-Vorlagen für Aufgabe (Task-Header), Info, Arbeitsauftrag, Abgabe, Selbsttest und verborgene Musterlösung. Verwenden, sobald eine Lerneinheit, ein Projekt-Abschnitt oder eine einzelne Aktivität für die Moodle-Kurse angelegt oder geändert wird.
---

# Lerneinheit im Kursdesign bauen

Ziel: Jede Lerneinheit sieht **optisch und strukturell gleich** aus. Vorlagen unten **wörtlich** übernehmen, nur die
`{{Platzhalter}}` füllen. Keine eigenen Varianten, Farben oder Zusatzabschnitte erfinden.

## 1 Reihenfolge der Aktivitäten (immer diese)

| # | Aktivität | modname | Name (exakt so, mit Emoji) | sichtbar |
|---|---|---|---|---|
| 1 | Aufgabe (Task-Header) | label | `Aufgabe {{Kürzel}}` | ja |
| 2 | Info (Folienbuch mit PDF-Knopf) | book | `📖 Info: {{Thema}}` | ja |
| 3 | Projektunterlagen *(nur falls nötig)* | book | `📂 Projektunterlagen {{Kürzel}} – {{Firma}}` (Kürzel Pflicht: gleiche Namen verlinkt Moodles Autolink-Filter auf das falsche Buch) | ja |
| 4 | Arbeitsauftrag | page | `✏️ Arbeitsauftrag {{Kürzel}}: {{Titel}}` | ja |
| 5 | Abgabe | assign | `📤 Abgabe {{Kürzel}}: {{Ergebnis}}` | ja |
| 6 | Selbsttest (zum Schluss) | quiz | `✅ Selbsttest {{Kürzel}}: {{Thema}}` | ja |
| 7 | Musterlösung | page | `🔑 Musterlösung {{Kürzel}}` | **nein** (Lehrkraft blendet ein) |

Mehrere Info-Seiten oder Arbeitsaufträge sind erlaubt, wenn das Thema es erfordert, z. B. Info 1 und Info 2 bei
135 min. Die Reihenfolge der Typen bleibt dabei gleich. Das Plugin legt neue Aktivitäten verborgen an – Aktivitäten 1–6
mit `visible=True` anlegen (macht `add()` in `tools/mb.py` standardmäßig), die Musterlösung verborgen.

### Info als Folienbuch (Standard)
Die Info ist immer ein **Präsentationsbuch** (book, Name `📖 Info: {{Thema}}`): ein Kapitel = eine Folie mit `folie()` aus
`tools/mb.py` (Titel, 3–6 Stichpunkte, **eigene Grafik** rechts, optional Tabelle/Befehle als `extra`, Merke). Die Lehrkraft
präsentiert (F11) oder lässt selbst lesen. **Alles Wesentliche auf die Folie – kein `<details>`/Aufklappen**, keine
„Folie x/y“-Nummern. Erste Folie „Ausgangslage“, letzte „Das Wichtigste auf einen Blick“ mit Weiterlesen. Bewährt: 6–10 Folien
und 2–4 eigene Grafiken je Einheit. Eine Info-**Seite** (Vorlage in Abschnitt 4) nur, wenn die Lehrkraft das ausdrücklich will.

### PDF-Knöpfe (Standard, nach jeder Einheit)
Jede Einheit bekommt ihre Papierfassung als PDF direkt in Moodle:
- im **Info-Buch** (Beschreibung): „📄 Folien als PDF herunterladen“ (Folien-Handout),
- im **Arbeitsauftrag** unter dem Material-Kasten: „📄 Info-Folien als PDF“ und „🖨️ Arbeitsblatt zum Ausdrucken“,
- in der verborgenen **Musterlösung** oben: „📄 Arbeitsblatt – Lösung (PDF)“.

Ablauf im Bau-Skript (alles aus `tools/folien.py`, Beispiel im Kopf der Datei):
```python
ids = unit(SECTION, K, AUFGABE, None, None, None, AA_NAME, AA_INTRO, AA, ABGABE, ABGABE_TEXT, TEST, GIFT, LOESUNG)
buch = einheit_folien(K, SECTION, ids['aa'], None, dauer=20, thema=THEMA, folien=FOLIEN)   # Buch vor den Arbeitsauftrag
einheit_pdfs(K, SECTION, ids['aa'], ids['loesung'], buch, len(FOLIEN), dauer=20)            # Blätter bauen, Knöpfe setzen
kachel(K, SECTION, farbe(K))                         # Bildkachel (from kachelbilder import kachel; Motiv nur bei Projektkacheln)
```
`unit(..., info_name=None, ...)` legt keine Info-Seite an. `einheit_pdfs()` ruft `export_unit.py`, `folien_bilder.py` und
`build_all.py` auf (Word erzeugt die PDFs) und setzt die Knöpfe – wiederholbar, also nach jeder Änderung an Folien, Arbeitsauftrag
oder Musterlösung erneut ausführen, sonst passen Moodle und PDF nicht mehr zusammen. Papier-Feinheiten (Einleitung, Bilder,
Ausfülltabellen, Kästchenzeilen) stehen in `arbeitsblaetter/<Kurs>/<K>/anpassung.json`, Regeln im Skill `arbeitsblatt-papier`.
Die Übung (aus dem Selbsttest) wird nur auf Wunsch gedruckt: dann `"Übung"`, `"Übung - Lösung"` in `"nur"` ergänzen.
Python mit PyMuPDF, Node.js mit den npm-Paketen des Generators und Chrome/Edge bringt der Installer „KI-Kursbauer Lokal“ mit
(Pfade in CLAUDE.md); **Microsoft Word** muss auf dem Rechner sein. Fehlt etwas, die Einheit trotzdem fertig bauen und der
Lehrkraft sagen, was fehlt.
Variante **ohne Abgabe** (z. B. Erwachsenenbildung): `unit(..., abgabe_name=None)`, Kursfahrplan-Schritte
ohne „📤 Abgabe“ (`fahrplan(..., steps=...)`), Arbeitsauftrag „Halten Sie Ihre Ergebnisse in Ihren eigenen Unterlagen fest“.

## 2 Umfang und Sprache
- **Realistisch halten:** Die Zeit aus der Aufgabe ist die Obergrenze. Richtwerte pro 90 min:
  Info ≈ 15–20 min Lesezeit, Arbeitsauftrag 5–7 Aufgaben ≈ 40–50 min, Abgabe 5 min, Selbsttest 10 Fragen ≈ 10–15 min.
- Niveau und Inhalt der Original-Arbeitsblätter übernehmen, **keine neuen Themen** dazunehmen.
- Anrede **„Sie“**. Eigene Texte schreiben, keine Buch- oder Händlertexte übernehmen.
- **Quellen nach `.claude/skills/moodle-kurs/quellenpool.md`:** Fachlich bevorzugt auf **Elektronik-Kompendium** stützen
  (eigene Formulierung, passende Seite unter „🔗 Weiterlesen“ in der Info verlinken), Bilder von Wikimedia Commons.
- Schülerinnen und Schüler arbeiten selbstständig am Rechner (SOL): Aufträge müssen ohne Lehrkraft verständlich sein.
- Wo ein Bild nötig, aber noch nicht vorhanden ist, den Bild-Platzhalter (Abschnitt 4) einsetzen; vorhandene Bilder direkt
  hochladen (Skill `moodle-kurs`, Phase 6).
- Zeitangaben im Arbeitsauftrag pro Aufgabe `<small>(10 min)</small>`.
- **Rechenwege mit Zehnerpotenzen:** In Info-Beispielen und Musterlösungen Vorsätze zuerst durch Zehnerpotenzen ersetzen,
  dann rechnen, Ergebnis wieder mit Vorsatz: `I = 6 mC / 2 s = 6 · 10⁻³ As / 2 s = 3 · 10⁻³ A = 3 mA`.
- **Quellen minimalistisch:** Stammen Aufgaben aus Fachbüchern oder offenen Materialien, am Ende des Arbeitsauftrags eine
  Zeile `<p style='color:#6c757d;font-size:.85em;margin-top:16px'>📚 Aufgaben in Anlehnung an: {{Titel, Verlag, Auflage Jahr, Seite}}</p>`.
  **Quellen immer dezent an der Stelle, wo sie gebraucht werden – keine zentrale Quellenseite:**
  Bildquelle in der Bildunterschrift, KI-Inhalte mit grauer Zeile `🤖 … mit KI erstellt ({{Werkzeug, Jahr}}) und überarbeitet`.
  Keine Buchscans oder Händlerfotos hochladen.
- **Bilder:** mit `upload()`/`figure()` aus `tools/mb.py` (Funktion `local_kikursbauer_upload_file`) in dieselbe Aktivität laden
  und als `<img src='@@PLUGINFILE@@/datei.png' alt='…' style='max-width:100%;height:auto'>` einbinden; fremde Bilder mit Quelle.
  PNGs mit Transparenz vor der Umwandlung in JPG auf **weißen Grund** legen und das Ergebnis ansehen.
  Übersichten (z. B. Kursfahrplan) als Bootstrap-Karten statt breiter Tabellen.

## 2a Operatoren statt Fragen (Pflicht)

**Jede Aufgabenstellung beginnt mit einem Operator, nie mit einer Frage.** Das gilt für Aufgabenkarten, Arbeitsaufträge,
Papierblätter, Übungen, Klassenarbeiten **und die Fragen der Selbsttests – auch bei Multiple Choice**. In einer
Aufgabenstellung steht kein Fragezeichen.

| Anforderung | Operatoren |
|---|---|
| wiedergeben | Nennen Sie · Benennen Sie · Geben Sie an · Beschreiben Sie · Markieren Sie |
| verstehen und anwenden | Erläutern Sie · Ordnen Sie zu · Berechnen Sie · Ermitteln Sie · Bestimmen Sie · Lesen Sie ab · Ergänzen Sie · Zeichnen Sie · Skizzieren Sie · Prüfen Sie |
| beurteilen und übertragen | Begründen Sie · Beurteilen Sie · Bewerten Sie · Vergleichen Sie · Entwickeln Sie · Nehmen Sie begründet Stellung |

Umformulieren nach diesem Muster:

| statt | so |
|---|---|
| „Warum bleibt eine Abweichung?“ | „**Begründen Sie**, warum eine Abweichung bleibt.“ |
| „Was passiert, wenn der Wert steigt?“ | „**Beschreiben Sie**, wie sich ein größerer Wert auswirkt.“ |
| „Welche Einstellung erfüllt beides?“ | „**Ermitteln Sie** die Einstellung, die beides erfüllt.“ |
| „Wie lange dauert es bis …?“ | „**Bestimmen Sie** die Zeit, bis …“ |
| „Darf die Firma so ausliefern?“ | „**Beurteilen Sie**, ob die Firma so ausliefern darf.“ |
| MC-Stamm „Welche Aussage stimmt?“ | „**Wählen Sie** die zutreffende Aussage **aus**.“ |
| MC-Stamm „Was ist die Nachstellzeit?“ | „**Geben Sie an**, was die Nachstellzeit ist.“ |

- Statt „Erklären Sie“ durchgehend **„Erläutern Sie“** (Operator der Bildungspläne).
- Mehrere Teilleistungen in einer Teilaufgabe mit **je eigenem Operator** aneinanderreihen.
- Rechenfragen in GIFT: Stamm als Aufgabe formulieren („**Berechnen Sie** … in A/K.“), die Angaben stehen davor.
- **Vor dem Hochladen prüfen:** kein Fragezeichen in Aufgabentexten, Aufgabenkarten und GIFT-Fragestämmen.
  Szenariotexte, Zitate und Folientitel dürfen Fragen bleiben – sie sind keine Aufgabenstellungen.

## 3 Technische Regeln
- HTML-Attribute immer mit **einfachen Anführungszeichen** (`style='…'`). So muss im `settings`-JSON nichts escaped
  werden. Deutsche Anführungszeichen „…“ sind unproblematisch.
- `add_module` hängt ans Abschnittsende an. Deshalb **innerhalb eines Abschnitts nacheinander** anlegen.
- **Vorhandenes HTML ändern (lesen → ersetzen → speichern):** Die Schnittstelle liefert Bilder als
  `…/webservice/pluginfile.php/…`-Links. Diese vor dem Speichern wieder zu `@@PLUGINFILE@@/datei` machen – `update()` und
  `sections()` in `tools/mb.py` tun das automatisch, direkte `call(...)`-Aufrufe nicht.
- Korrekturen mit `update_module`, Reihenfolge mit `move_module`. Löschen kann das Plugin nicht – das macht die Lehrkraft in Moodle.
- Kurse im **Kachelformat** (`format: tiles`, falls installiert). Eine Lerneinheit = ein Abschnitt = eine Kachel.
  Den Abschnittsnamen kurz halten, er ist der Kacheltitel (z. B. „A2 PC-Hardware konfigurieren“).
- **Bildkachel je Abschnitt (Standard):** `kachel()` aus `tools/kachelbilder.py` – Projektkachel mit Motiv, Lerneinheiten in
  der Projektfarbe ohne Motiv mit Kürzel-Plakette (Skill `moodle-kurs`, „Bildkacheln“). Icons mit `set_icons()` nur auf Wunsch.
- Bau-Skripte nutzen `tools/mb.py` (Helfer `unit()`, `aufgabe()`, `aa()`, `upload()`, `figure()`). Den GIFT-Text des
  Selbsttests zusätzlich als `arbeitsblaetter/<Kurs>/<Kürzel>/selbsttest.gift` speichern.
- **Formelzeichen mit Index immer echt tiefstellen:** `K<sub>PR</sub>`, `T<sub>n</sub>` – nie „KPR“ und nie Unicode-Tiefstellungen.
  Das gilt für Seiten, Bücher, Bildunterschriften **und GIFT** (`<sub>` funktioniert dort).
- **Querverweise auf andere Einheiten als „Kachel A5“** schreiben, weil die Aufgaben im Arbeitsauftrag ebenfalls A1, A2 … heißen.
- **Externe Links vor dem Einbau mit `curl` prüfen** (Status 200).
- **Zahlen aus Simulationen/Laboren nachmessen**, bevor sie in Info, Musterlösung und Papier stehen.
- **Interaktive Labore/Simulatoren (JavaScript) als eigene Aktivität:** Seite „🔬 Labor …“ direkt **vor** dem Arbeitsauftrag
  (freiwillige Labore über der Musterlösung), im Arbeitsauftrag nur ein Knopf „in neuem Tab öffnen“
  (`/mod/page/view.php?id=<cmid>`, `target='_blank'`). Im Kachel-Popup von Tiles läuft kein JavaScript. Solche Seiten nie im
  Moodle-Editor speichern (das Skript kann verloren gehen) – nur per Bau-Skript ändern. Bausteine in `tools/labor.py`:
  `geruest()` (Labor-Gerüst mit Vollbild-Knopf und Hinweis fürs Kachel-Popup), `labor_seite()`, `mit_labor()`/`labor_knopf()`.
- **Eigene Grafiken vor dem Hochladen ansehen** (Kontaktbogen mit PyMuPDF): Titel passt in die Breite (`svg_text(..., maxw=…)`),
  keine Beschriftung auf Kurven, Hilfslinien oder Kreisen, Achsenzahlen laufen nicht zusammen.
- Abschnitte, die noch nicht fertig sind, verborgen lassen; wenn sie fertig sind, mit `update_sections` einblenden.
- Danach mit `core_course_get_contents` (excludecontents) Reihenfolge und Sichtbarkeit prüfen und den Stand mit den
  cmids in CLAUDE.md eintragen.

### Selbsttest (quiz)
- settings: `{"grade": 10, "attempts": 0, "questionsperpage": 1, "preferredbehaviour": "interactive", "shuffleanswers": 1}`
- intro: `<p>10 Fragen mit Sofort-Feedback, beliebig oft wiederholbar. Ziel: mindestens 80 %.</p>`; bei Zahlen-Eingaben
  zusätzlich `<p>⚠️ Zahlen immer mit <b>Dezimalpunkt</b> eingeben, z. B. <code>0.25</code> statt <code>0,25</code>.</p>`
  (gilt, wenn die Site-Sprache Englisch ist – sonst prüfen, wie Moodle Dezimalzahlen liest).
- 10 Fragen im GIFT-Format, Namen `::{{Kürzel}}01 Stichwort::`. Rechenfragen mit **anderen Zahlen** als im
  Arbeitsauftrag. Numerisch `{#18:0.1####Rechenweg}`, sonst Multiple Choice/Zuordnung mit `####`-Feedback.
- GIFT: `= ~ # { } :` im Text mit `\` escapen, also Formeln als `P \= U · I`. Keine Doppelpunkte im Feedback.
  Indizes als `K<sub>PR</sub>`, Fragennamen zwischen `::…::` ohne HTML.
  Fragen lassen sich über die Schnittstelle **nicht ändern** und nicht mehr ergänzen, sobald es Versuche gibt – bei Korrekturen
  einen neuen Test anlegen, den alten löscht die Lehrkraft.

### Teamabgaben nur in KAIT-Kursen
Teamabgaben, Team-Hinweise und optionale Einheiten im KAIT-Stil gehören **nicht** zum normalen Kursdesign – nur in Kursen,
die in CLAUDE.md als KAIT-Kurs vermerkt sind, und dann nach Skill **`kait-kurs`**. Sonst gibt es nur Einzelabgaben.

### Abgabe (assign)
- settings: `{"submissiontypes": ["onlinetext", "file"], "grade": 10}`
- intro: `<p>Geben Sie {{was genau}} ab: als Online-Text oder als Datei.</p>`

### Weitere Aktivitätstypen (local_kikursbauer ab 1.1.0)
- **Datei** (`resource`): `{"files": [{"filename": "vorlage.xlsx", "content": "<base64>"}]}` – z. B. Tabellenvorlagen, Lösungsdateien (verborgen).
- **Ordner** (`folder`): wie Datei, mehrere Dateien, Unterordner über `"filepath": "/sub/"`.
- **H5P** (`h5pactivity`): `{"package": {"filename": "x.h5p", "content": "<base64>"}}`. Das Paket darf nur Inhaltstypen nutzen, die auf
  der Instanz installiert sind – vorher `local_kikursbauer_site_info` abfragen.
- **Feedback** (`feedback`, z. B. Reflexion): `{"items": [{"typ": "textarea", "name": "Was nehme ich mit?", "presentation": "60|5"},
  {"typ": "multichoice", "name": "Wie sicher fühle ich mich?", "presentation": "r>>>>>sicher|teils|unsicher"}], "anonymous": 2}`.

## 4 HTML-Vorlagen

### Aufgabe (label, intro) – Struktur fest, nichts weglassen oder ergänzen
```html
<div style='border-left:6px solid #0f6cbf;background:#eef5fc;padding:14px 18px;border-radius:8px'><h4 style='margin-top:0'>📋 Aufgabe</h4><h5 style='color:#0f6cbf;border-bottom:1px solid #c9dcf0;padding-bottom:3px'>Organisatorische Angaben</h5><p><b>Geschätzte Bearbeitungsdauer:</b> {{x}} min</p><p><b>Voraussetzungen (z. B. bereits erledigte Projekte):</b> {{xy oder –}}</p><p><b>Pflicht- oder optionale Aufgabe:</b> {{Pflicht}}</p><h5 style='color:#0f6cbf;border-bottom:1px solid #c9dcf0;padding-bottom:3px'>Fachliche Angaben</h5><p><b>Problemstellung:</b></p><p>{{Situation im Kundenauftrag, 2–4 Sätze}}</p><p><b>Lernziele:</b></p><ul><li>{{…}}</li></ul><h5 style='color:#0f6cbf;border-bottom:1px solid #c9dcf0;padding-bottom:3px'>Qualitätskriterien</h5><p><b>Definition of Done:</b></p><ul><li>{{…}}</li><li>Selbsttest mit mindestens 80 % bestanden</li></ul><p><b>Review-Kriterien:</b></p><ul><li>{{…}}</li></ul></div>
```

### Info (page, content) – nur wenn die Lehrkraft eine Info-Seite statt des Folienbuchs will
Die Elemente unten (Weiterlesen-Kasten, Erklärgrafiken, Flussdiagramme) gelten genauso für die Folien.
Intro der Seite: `<p>{{Kurzbeschreibung}} (ca. {{x}} min)</p>`
```html
<h3>1 {{Überschrift}}</h3><p>…</p><table class='table table-sm table-bordered' style='max-width:720px'><thead><tr><th>…</th></tr></thead><tbody><tr><td>…</td></tr></tbody></table><p>💡 <b>Merke:</b> …</p><h3>2 …</h3>…<p>✏️ Weiter geht es mit dem <b>Arbeitsauftrag</b>.</p>
```
Vor „✏️ Weiter geht es …“ steht (wenn es passende Seiten gibt) der Kasten
`<div style='border-left:4px solid #6c757d;background:#f8f9fa;padding:8px 14px;border-radius:6px;margin:16px 0'><b>🔗 Weiterlesen im Elektronik-Kompendium</b><ul style='margin:4px 0 0'><li><a href='{{URL}}' target='_blank'>{{Seitentitel}}</a></li></ul></div>`
(2–4 Links, URLs vorher aufrufen und prüfen, Titel kurz halten).
**Schwierige, abstrakte Themen** (z. B. Verschlüsselung, Signatur, Zertifikate, Protokollabläufe) immer mit **Erklärgrafiken** statt
nur Text/Tabellen: nummerierte Schritte, Personen/Server/Browser als Symbole, Angreifer sichtbar, Sequenzdiagramm für Protokollabläufe.
Zeichnen mit `tools/zeichnen.py` (Klasse `Bild`, Symbole Schlüssel/Schloss/Dokument/Person/Server/Browser/CA/Zertifikat/Stempel/Muster,
**fester Farbcode: öffentlich grün, privat rot, Sitzungsschlüssel blau, Angreifer lila, CA orange**; Verschlüsselung → öffentlicher
Schlüssel = offenes Vorhängeschloss `oeffentlich()`, privater = Schlüssel; Signatur → privater Schlüssel = Stempel `stempel()`,
öffentlicher = Musterabdruck `muster()`, Signatur = Abdruck `siegel()`); einbauen per Platzhalter `{BILD:datei.png|Bildunterschrift}`
und `bilder_einsetzen()`.
**Abläufe** (Schritt → Schritt) nie als `<pre>`-Pfeilkette, sondern mit `flussdiagramm([...])` aus `tools/mb.py`.
Abläufe mit **Ja/Nein-Verzweigung** mit `entscheidung(schritte, frage, ja, nein)`.
**Informationsflussdiagramme von IoT/CPS** im Stil der Prüfungen mit **drei Ebenen nebeneinander** (Feldebene | Edge | Cloud)
mit `ebenen_grafik()` aus `tools/mb.py`. `<pre>` nur für echten Code, Befehle und Rechenwege.
Elemente: `<h3>` nummeriert, Tabellen `table table-sm table-bordered` mit `max-width:720px`, Merksätze `💡 <b>Merke:</b>`,
Warnhinweise `⚠️ <b>Achtung:</b>`.

### Arbeitsauftrag (page, content)
```html
<div style='background:#f4f6f8;padding:10px 14px;border-radius:6px'><p style='margin:0'><b>Material:</b> {{…}}<br><b>Ergebnis:</b> Schreiben Sie Ihre Antworten in die <b>Abgabe {{Kürzel}}</b> (Online-Text) oder in ein Dokument, das Sie dort hochladen.</p></div><h4>A1 · {{Titel}} <small>({{x}} min)</small></h4><p>…</p><h4>A2 · …</h4>…<p>💡 <b>Tipp:</b> …</p><hr><p>📤 Danach: Ergebnisse in der <b>Abgabe {{Kürzel}}</b> einreichen und zum Schluss den <b>Selbsttest {{Kürzel}}</b> machen.</p>
```

### Musterlösung (page, content, visible false)
Intro: `<p>Wird von der Lehrkraft freigegeben.</p>`. Inhalt: pro Aufgabe `<h4>A1 · {{Titel}}</h4>` mit Lösung, Ergebnisse
**fett**, Rechenwege vollständig.

### Projektunterlagen (book)
**Name immer mit Kürzel: `📂 Projektunterlagen A1 – {{Firma}}`** und im Arbeitsauftrag (Material-Zeile) genau diesen Namen nennen.
Grund: Moodles Filter „Aktivitätsnamen automatisch verlinken“ macht aus dem Namen im Text einen Link – bei mehreren gleichnamigen
Büchern auf irgendeines. Das gilt für **alle** Aktivitätsnamen: kein Name darf im Kurs doppelt vorkommen (`add()` bricht sonst ab).
Ein Kapitel pro Dokument. Kopfzeile je Kapitel: `<p style='color:#7f8c8d'><i>{{Art des Dokuments}}</i></p>`, danach `<h4>`-Gliederung.

### Bild-Platzhalter (überall, wo ein Bild fehlt)
```html
<div style='border:2px dashed #e67e22;background:#fff7ec;padding:8px 12px;border-radius:6px;margin:10px 0'>📷 <b>BILD HIER:</b> {{was genau, ggf. Quelle im Original-PDF}}</div>
```

### Projekt-Abschnitt (update_sections, summary des Projekt-Abschnitts)
```html
<div style='border-left:6px solid #16a085;background:#eefaf6;padding:14px 18px;border-radius:8px'><h4 style='margin-top:0'>🏭 Kundenauftrag: {{Firma}}</h4><p>{{Ausgangssituation}}</p><table class='table table-sm table-bordered' style='max-width:640px'><thead><tr><th>Schritt</th><th>Was Sie tun</th><th>Zeit</th></tr></thead><tbody><tr><td>{{A1}}</td><td>…</td><td>{{x}} min</td></tr></tbody></table><p><b>Projektergebnis:</b> …</p></div>
```

### Lerneinheits-Abschnitt (update_sections)
Name: `{{Kürzel}} {{Titel}}`, z. B. „A2 PC-Hardware konfigurieren“. Summary: `<p>{{ein Satz zum Inhalt}} ⏱ {{x}} min</p>`
