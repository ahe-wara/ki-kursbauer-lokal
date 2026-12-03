# Moodle Course Builder

Ziel: Claude baut über das Moodle-Plugin **local_kikursbauer** komplette Moodle-Kurse mit Inhalt.

**Skills (immer verwenden):** `moodle-kurs` (Gesamtablauf eines Kurses: Import → Konzept → Gerüst → Einheiten → Bilder/Icons → Check)
· `moodle-lerneinheit` (Vorlagen je Einheit) · `arbeitsblatt-papier` (Papierblätter) · `klassenarbeit` (schriftliche Arbeiten) · `kait-kurs` (**nur** für KAIT-Kurse: Teamabgaben, optionale Einheiten).
Dauerhafte Helfer für Bau-Skripte: `tools/mb.py` (Moodle-Aufrufe, Einheit bauen, Upload, Icons, Kursfahrplan), `tools/zeichnen.py` (Grafiken), `tools/kachelbilder.py` (Bildkacheln für Tiles).

## Umgebung (bitte ausfüllen)
- Moodle-Instanz: `https://…` (Moodle 4.5–5.1), Plugin local_kikursbauer 1.1.0
- Eigener Kursbereich (Kategorie): Name `…`, ID `…`
- MCP-Server „kikursbauer“ (user scope) über `tools/kikursbauer_mcp.py`, Token persönlich (Rolle „KI-Kursbauer“)
- Site-Sprache: `…` (bei Englisch in numerischen GIFT-Antworten Dezimalpunkt verwenden)
- Kursformat Tiles installiert: ja / nein
- KAIT-Kurse (Skill `kait-kurs`): `…` (Kurs-IDs, sonst „keine“)

## Regeln
- **Den Token nie im Chat ausgeben.** Er steht in `~/.claude.json`; Skripte lesen ihn von dort oder aus `MOODLE_TOKEN`.
- **Vor dem Löschen in Moodle immer nachfragen.** Das Plugin kann selbst nichts löschen – das macht die Lehrkraft in Moodle.
- Neue Kurse, Abschnitte und Aktivitäten entstehen **verborgen**; einblenden erst, wenn sie geprüft sind.
- Keine personenbezogenen Daten (Schülerinnen und Schüler, Kolleginnen und Kollegen) in Kurse, Skripte oder Prompts.
- Originalkurse nie verändern – neue Kurse im eigenen Kursbereich anlegen.
- **Operatoren statt Fragen:** Jede Aufgabenstellung beginnt mit einem Operator (Nennen Sie · Erläutern Sie · Berechnen Sie ·
  Beurteilen Sie …) und enthält kein Fragezeichen – in Aufgabenkarten, Arbeitsaufträgen, Papierblättern, Klassenarbeiten und in
  Selbsttest-Fragen, auch bei Multiple Choice. Liste und Umformulierungs-Muster im Skill `moodle-lerneinheit`, Abschnitt
  „2a Operatoren statt Fragen“. Szenariotexte, Zitate und Folientitel dürfen Fragen bleiben.
- **Arbeitsblatt-Umfang:** 90 min → höchstens 4 Seiten, 135 min → höchstens 6; Schreibplatz je Teilaufgabe 2,5 Karozeilen
  (Rechnungen 4). `build_all.py` prüft das Budget, Details im Skill `arbeitsblatt-papier`.

## Ablage
Pro Kurs ein Ordner: `konzept/<Kurs>/` (Bestandsaufnahme.md, Konzept.md, Pruefprotokoll.md, `bauskripte/`, `bilder/`) und
`arbeitsblaetter/<Kurs>/<Kürzel>/` (selbsttest.gift, anpassung.json, fertige Blätter). Kursübergreifendes: `konzept/allgemein/`.
Alte Kurssicherungen (.mbz, **ohne Nutzerdaten**) in `import/`.

## Fehlersuche
- Fehlermeldungen der Funktionen kommen im Klartext zurück (z. B. `notowncategory` = Kurs liegt nicht im eigenen Kursbereich,
  `invalidsettingkey` = Einstellung für diesen Aktivitätstyp nicht erlaubt, `quizhasattempts` = Test hat schon Versuche).
- Nach einem Plugin-Update ist am Rechner nichts zu tun – die Werkzeugliste kommt aus dem Plugin. Claude Code neu starten.
- Bilder aus Seiten und Buchkapiteln lassen sich über den Webservice nicht herunterladen → Originale lokal unter `konzept/<Kurs>/bilder/` aufheben.

## Stand der Kurse
<!-- Hier trägt Claude je Kurs ein: Kurs-ID, Abschnitte, cmids, offene Punkte. -->
