"""Zieht die Selbsttest-Fragen (GIFT) aus einem Bau-Skript und legt sie als arbeitsblaetter/<Kürzel>/selbsttest.gift ab.

Aufruf: python gift_aus_bauskript.py ../../konzept/KURS/bauskripte/build_a.py A1 A2 A3
Das Skript wird mit einem Ersatz für tools/mb.py ausgeführt: Moodle wird nicht angesprochen, unit() merkt sich nur den GIFT-Text.
Vorhandene selbsttest.gift-Dateien werden nur überschrieben, wenn --force angegeben ist.
"""
import os, runpy, sys, types
sys.stdout.reconfigure(encoding='utf-8', errors='replace')   # Windows-Konsole (cp1252) kennt „→“ nicht

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if a != '--force']
skript, wanted, force = args[0], set(args[1:]), '--force' in sys.argv
CAP = {}

fake = types.ModuleType('mb')
noop = lambda *a, **k: {}
for name in ('call', 'contents', 'existing', 'add', 'sections', 'update', 'upload', 'figure', 'set_icons'):
    setattr(fake, name, noop)
for name in ('aufgabe', 'ph', 'table', 'link', 'aa', 'cc', 'fahrplan', 'weisser_grund'):
    setattr(fake, name, lambda *a, **k: '')
fake.QUIZ, fake.ASSIGN, fake.QUIZ_INTRO, fake.QUIZ_INTRO_NUM, fake.COURSE, fake.H5 = {}, {}, '', '', 7, ''


def unit(section, k, *a, gift=None, **kw):
    CAP[k] = gift if gift is not None else a[10]      # 13. Parameter von unit() in tools/mb.py
    return {}


fake.unit = unit
fake.__all__ = [n for n in dir(fake) if not n.startswith('__')]
sys.modules['mb'] = fake
runpy.run_path(skript, run_name='bau')

for k, gift in CAP.items():
    if wanted and k not in wanted:
        continue
    ziel = os.path.join(BASE, k, 'selbsttest.gift')
    if os.path.exists(ziel) and not force:
        print(f'{k}: vorhanden, übersprungen (--force zum Überschreiben)')
        continue
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    open(ziel, 'w', encoding='utf-8').write(gift.strip() + '\n')
    print(f'{k}: {gift.count("::") // 2} Fragen → {ziel}')
