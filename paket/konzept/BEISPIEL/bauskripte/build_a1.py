"""Muster-Bau-Skript (frei erfunden): eine Lerneinheit A1 nach Skill moodle-lerneinheit in Abschnitt 2 eines Testkurses.

Aufruf im Projektordner:   set MOODLE_COURSE=<Kurs-ID>   →   python konzept/BEISPIEL/bauskripte/build_a1.py
Wiederholbar: Aktivitäten, die es im Abschnitt schon gibt (gleicher Name), werden nicht doppelt angelegt.
Der GIFT-Text wird zusätzlich nach arbeitsblaetter/BEISPIEL/A1/selbsttest.gift geschrieben (Quelle für die Papier-Übung).
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from mb import aa, aufgabe, sections, table, unit  # noqa: E402

K, SECTION = 'A1', 2

sections([{'section': SECTION, 'name': 'A1 Ohmsches Gesetz anwenden',
           'summary': '<p>Vorwiderstand für eine Betriebs-LED berechnen. ⏱ 90 min</p>', 'visible': False}])

AUFGABE = aufgabe(
    90, 'keine',
    'Die (erfundene) Muster GmbH baut eine Steuerbox mit Betriebs-LED an 5 V. Sie sollen den passenden Vorwiderstand bestimmen.',
    ['Zusammenhang von Spannung, Strom und Widerstand erläutern', 'Vorwiderstände berechnen und auswählen'],
    ['Abgabe A1 mit Rechenwegen eingereicht'],
    ['Rechenweg mit Einheiten', 'Auswahl aus der E12-Reihe begründet'])

INFO = ('<h3>1 Das ohmsche Gesetz</h3><p>Strom, Spannung und Widerstand hängen zusammen: <b>U = R · I</b>.</p>'
        + table(['Größe', 'Formelzeichen', 'Einheit'], [['Spannung', 'U', 'V'], ['Strom', 'I', 'A'], ['Widerstand', 'R', 'Ω']])
        + '<p>💡 <b>Merke:</b> Erst Vorsätze durch Zehnerpotenzen ersetzen, dann rechnen.</p>'
        + '<p>✏️ Weiter geht es mit dem <b>Arbeitsauftrag</b>.</p>')

AA = aa('Info A1, Taschenrechner', K, [
    ('A1 · Spannung am Vorwiderstand', 10, '<p>Die LED braucht 2 V. Berechnen Sie die Spannung am Vorwiderstand bei 5 V.</p>'),
    ('A2 · Vorwiderstand berechnen', 15, '<p>Es sollen 10 mA fließen. Berechnen Sie den Vorwiderstand.</p>'),
])

GIFT = r"""::A101 Formel:: Welche Formel beschreibt das ohmsche Gesetz? {=U \= R · I ~U \= R / I ~U \= I / R}

::A102 Rechnen:: An einem Widerstand liegen 6 V, es fließen 0.02 A. Wie groß ist der Widerstand in Ω? {#300:1####R \= 6 V / 0.02 A \= 300 Ω}
"""

LOESUNG = ('<h4>A1 · Spannung am Vorwiderstand</h4><p>U<sub>R</sub> = 5 V − 2 V = <b>3 V</b></p>'
           '<h4>A2 · Vorwiderstand berechnen</h4><p>R = 3 V / (10 · 10⁻³ A) = <b>300 Ω</b> → aus der E12-Reihe <b>330 Ω</b></p>')

ids = unit(SECTION, K, AUFGABE,
           '📖 Info: Ohmsches Gesetz', '<p>Grundlagen zum ohmschen Gesetz (ca. 15 min)</p>', INFO,
           '✏️ Arbeitsauftrag A1: Vorwiderstand berechnen', '<p>Zwei Aufgaben zur Betriebs-LED</p>', AA,
           '📤 Abgabe A1: Rechenwege', 'Geben Sie Ihre Rechenwege ab: als Online-Text oder als Datei.',
           '✅ Selbsttest A1: Ohmsches Gesetz', GIFT, LOESUNG)

ziel = os.path.join(ROOT, 'arbeitsblaetter', 'BEISPIEL', K)
os.makedirs(ziel, exist_ok=True)
open(os.path.join(ziel, 'selbsttest.gift'), 'w', encoding='utf-8').write(GIFT)
print(ids)
