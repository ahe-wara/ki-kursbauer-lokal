---
name: kait-kurs
description: Zusatzregeln für Kurse im KAIT-Konzept (agile Teamarbeit, Aufgabenpool, Kanban, PDCA) – Teamabgaben ohne Moodle-Gruppen, Team-Hinweis im Kursfahrplan, optionale Einheiten kennzeichnen. NUR verwenden, wenn ein Kurs ausdrücklich als KAIT-Kurs geführt wird (in CLAUDE.md vermerkt) oder die Lehrkraft KAIT/Teamabgaben verlangt; immer zusätzlich zu moodle-lerneinheit, nie für andere Kurse.
---

# KAIT-Kurs: Zusatzregeln zum normalen Kursdesign

**Geltungsbereich:** Nur Kurse, die in CLAUDE.md als KAIT-Kurs vermerkt sind. Alle anderen Kurse bekommen **keine**
Teamabgaben, solange die Lehrkraft das nicht ausdrücklich sagt. Grundlage bleibt `moodle-lerneinheit`; dieser Skill ergänzt ihn nur.

## Operatoren statt Fragen
Auch Team- und Projektaufträge beginnen mit einem Operator (Planen Sie · Entwickeln Sie · Dokumentieren Sie ·
Präsentieren Sie), nie mit einer Frage. Siehe Skill `moodle-lerneinheit`, Abschnitt „2a Operatoren statt Fragen“.

## Das KAIT-Konzept in Kürze
Für den Moodle-Kurs wichtig:
- **Teams mit 3–4 Personen** als feste Arbeitseinheit, mindestens ein Halbjahr.
- **Aufgabenbasierter Unterricht** mit einem überschaubaren **Aufgabenpool** (höchstens die Aufgaben eines Blocks). Pflicht- und
  optionale Aufgaben, Zusatzaufgaben für die Differenzierung.
- **Struktur jeder Aufgabe:** Organisatorische Angaben (Titel, geschätzte Bearbeitungsdauer, beteiligte Fachbereiche, Voraussetzungen,
  Pflicht/optional) · Fachliche Angaben (Problemstellung, Lernziele, Fachinhalte) · Qualitätskriterien (Definition of Done = das
  abzugebende Artefakt, Review-Kriterien = was im Fachgespräch, Test oder in der Präsentation abgefragt werden kann). Das entspricht
  der Aufgabenkarte aus `moodle-lerneinheit`. „Beteiligte Fachbereiche“ und „Fachinhalte“ fehlen dort – nur auf Wunsch ergänzen.
- **Kanban-Board** der Teams (Offen · In Bearbeitung · Review · Erledigt, höchstens 3 Aufgaben in Bearbeitung und Review), **PDCA**,
  Wochenstart-Planung, Zwei-Wochen-Review. Das organisieren Lehrkraft und Teams außerhalb von Moodle – **nicht ungefragt in Moodle nachbauen**.
- Reviewformen: Fachgespräch, Kurzpräsentation, Demonstration, Moodle-Test, Code-Review, Dokumentationsprüfung, praktische Vorführung.

## Teamarbeit im Kurs (bewährte Festlegungen – mit der Lehrkraft bestätigen)
- Die Schülerinnen und Schüler arbeiten in Teams, **praktische Übungen macht aber jede Person selbst** (am eigenen Rechner bzw. Aufbau).
- Teamarbeit wird **nur im Kursfahrplan** erklärt – **nicht** in jedem Arbeitsauftrag.
- Abgaben sind einzeln, **pro Projekt genau eine Teamabgabe**.
- **Keine Moodle-Gruppen** nötig → normale Abgabe ohne Gruppenabgabe-Einstellung. Eine Person gibt für das Team ab und nennt alle
  Teammitglieder; die Noten der anderen trägt die Lehrkraft von Hand ein. (Wer Moodle-Gruppen nutzen will, stellt stattdessen
  die Gruppenabgabe in der Aufgabe ein – dann entfällt der Namenshinweis.)
- Der Selbsttest bleibt immer einzeln (individueller Checkpoint).

### Vorlagen (Farbe Team `#117a65`)
```python
TEAMFARBE = '#117a65'
KASTEN = (f"<div style='border-left:5px solid {TEAMFARBE};background:#e8f6f3;border-radius:8px;padding:10px 14px;margin-bottom:10px'>"
          "👥 <b>Teamabgabe:</b> Eine Person gibt für das ganze Team ab. Tragen Sie im Online-Text (oder auf der ersten Folie) "
          "die <b>Namen aller Teammitglieder</b> ein. Die praktischen Schritte hat jede Person selbst durchgeführt.</div>")
PILLE = (f" <span style='display:inline-block;background:#e8f6f3;color:{TEAMFARBE};border:1px solid #a2d9ce;border-radius:10px;"
         "padding:0 8px;font-size:.8em;font-weight:600;margin-left:6px'>👥 Teamabgabe</span>")
TEAMARBEIT = ("<li><b>Teamarbeit:</b> Sie arbeiten in festen Teams. Praktische Übungen macht jede Person selbst – helfen, erklären und "
              "vergleichen im Team ist ausdrücklich erwünscht. Abgaben sind einzeln, außer den <b>👥 Teamabgaben</b> (eine pro Projekt): "
              "Dort gibt eine Person für das Team ab.</li>")
OPT_PILLE = (" <span style='display:inline-block;background:#f4f6f9;color:#5a6472;border:1px dashed #b8c2d0;border-radius:10px;"
             "padding:0 8px;font-size:.8em;font-weight:600;margin-left:6px'>optional</span>")
```
Diese Konstanten in ein Bau-Skript des Kurses (z. B. `konzept/<Kurs>/bauskripte/teamabgaben.py`) übernehmen; das Skript soll
wiederholbar sein (vor dem Ersetzen prüfen, ob der Text schon umgestellt ist).

### Teamabgabe kennzeichnen
- Name der Abgabe: `📤 Teamabgabe {{Kürzel}}: {{Titel}}`
- Beschreibung beginnt mit dem grünen Kasten `KASTEN`.
- Aufgabenkarte, Definition of Done: „👥 Teamabgabe {{Kürzel}} eingereicht: …“. Reihenfolge der DoD-Punkte wie der Ablauf der Einheit
  (praktischer Aufbau → Einzelabgabe → Teamabgabe → Selbsttest).
- Arbeitsauftrag, Schlusssatz: „Danach: Ergebnisse **als Team** in der **👥 Teamabgabe {{Kürzel}}** einreichen (eine Person gibt für alle ab) …“
- Kursfahrplan: `PILLE` hinter dem Einheitennamen.

### Zwei Varianten
1. **Die ganze Abgabe der Einheit ist Teamarbeit** (typisch: Projektkacheln am Ende eines Projekts): bestehende Abgabe mit
   `update_module` umbenennen und wie oben kennzeichnen.
2. **Eine eigene Team-Teilaufgabe zusätzlich** (z. B. eine Projektpräsentation als letzte Teilaufgabe): Einzelabgabe bleibt,
   Teamabgabe als **zweite Abgabe direkt danach** (vor dem Selbsttest, mit `move_module` einsortieren). Teilaufgabe mit Schild
   „👥 Team“ in der Überschrift, Material-Kasten trennt „A1–A6 → Abgabe, A7 → Teamabgabe“, in der verborgenen Musterlösung
   **Bewertungshinweise** statt Lösung, Dauer der Einheit und Projektstunden anpassen. Dabei die Einzelabgabe **nicht** mit umbenennen.
- Gute Teamabgaben sind Ergebnisse, die das Projekt zusammenführen: Präsentation für den Kunden, Vorführung, Übergabedokument.

## Kursfahrplan in KAIT-Kursen
- Einstieg: Projekte mit Kundenaufträgen aus der Praxis (Firmen erfunden), feste Teams, praktische Übungen macht jede Person selbst;
  Ablauf Aufgabe → Info → Arbeitsauftrag → Abgabe → Selbsttest → Musterlösung (gestrichelt, gibt die Lehrkraft frei);
  Kleingedrucktes zu Projektunterlagen und Teamabgabe.
- Unter „Gut zu wissen“ der Punkt **Teamarbeit** (`TEAMARBEIT`, als Eintrag in `hinweise` von `fahrplan()`).

## Optionale Einheiten (Aufgabenpool, Differenzierung)
- Aufgabenkarte: „Pflicht- oder optionale Aufgabe: optional“, Problemstellung „In dieser optionalen Vertiefung …“.
- Kachel/Abschnittsname mit „(optional)“, Kurzbeschreibung beginnt mit „Optionale Vertiefung: …“.
- Kursfahrplan: graues, gestricheltes Schild `OPT_PILLE`; die Projektstunden zählen nur Pflicht („13 Std. + 2 optional“).
- **Pflicht-Einheiten dürfen nicht von optionalen abhängen** (Inhalte einer optionalen Einheit gehören nicht in eine
  Pflicht-Präsentation). Optionale Einheiten sind eigenständig, Voraussetzung ist eine Pflicht-Einheit davor.
