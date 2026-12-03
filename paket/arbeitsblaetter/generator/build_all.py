"""Baut die Blätter einer Einheit und füllt freien Platz am Seitenende mit zusätzlichen Kästchenzeilen.

Aufruf: python build_all.py C1
Ablauf: node build_unit.js → Word erzeugt PDFs → pro Seite wird der Platz unter dem letzten Kästchenfeld gemessen →
dieses Feld bekommt Zusatzzeilen (raster_extra.json) → neu bauen, bis sich nichts mehr ändert.
"""
import glob, json, os, shutil, subprocess, sys
import fitz

unit = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, '..', unit)
ROW = 284 / 20          # Kästchenhöhe in pt
SAFETY = 8              # pt Luft nach unten
WACHSTUM = 1            # so viele Seiten darf die Übung durch die Zusatzzeilen länger werden
# Seitenbudget fürs Arbeitsblatt: so viele Minuten Unterricht je Seite (90 min → 4 Seiten, 135 min → 6 Seiten).
# Eigener Wert je Einheit: "seiten": 5 in der anpassung.json. 0 = kein Budget (nur WACHSTUM wie bei der Übung).
MIN_PRO_SEITE = 22.5


def node():
    """Node.js: KB_NODE, sonst das vom Installer „KI-Kursbauer Lokal“ mitgelieferte, sonst das installierte."""
    for p in (os.environ.get('KB_NODE'), os.path.expandvars(r'%LOCALAPPDATA%\Programs\KI-Kursbauer\node\node.exe'),
              shutil.which('node')):
        if p and os.path.isfile(p):
            return p
    sys.exit('Node.js nicht gefunden – installieren (https://nodejs.org) oder KB_NODE setzen.')


def build():
    r = subprocess.run([node(), 'build_unit.js', unit], cwd=HERE, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        sys.exit('build_unit.js: ' + (r.stderr or r.stdout)[-2000:])
    r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', 'to_pdf.ps1', '-Folder', os.path.abspath(DIR)],
                       cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or not glob.glob(os.path.join(DIR, '*.pdf')):
        sys.exit('PDF-Umwandlung mit Microsoft Word fehlgeschlagen (Word installiert und einmal gestartet?): '
                 + (r.stderr or r.stdout)[-1500:])


def is_grid(d):
    col = d.get('fill') or d.get('color')
    return bool(col) and all(abs(c - 0.816) < 0.02 for c in col[:3])


def measure(pdf, schon=None):
    """Freien Platz am Seitenende messen und als Zusatzzeilen auf die Kästchenfelder der Seite verteilen
    (immer an das Feld mit den bisher wenigsten Zeilen)."""
    add = {}
    schon = schon or {}
    doc = fitz.open(pdf)
    for pno, page in enumerate(doc):
        H = page.rect.height
        words = page.get_text('words')
        footer = min([w[1] for w in words if w[4] == 'Seite'] or [H - 40])
        markers = sorted((w[1], w[4][5:-1]) for w in words if w[4].startswith('GRIDM'))
        if not markers:
            continue
        blocks = [b for b in page.get_text('dict')['blocks'] if b.get('type') == 0]
        text_blocks = []
        foot_tops = []
        for b in blocks:
            spans = [s for l in b['lines'] for s in l['spans'] if s['text'].strip() and not s['text'].startswith('GRIDM')]
            if not spans:
                continue
            if max(s['size'] for s in spans) <= 8.5 and b['bbox'][1] > 0.7 * H:
                foot_tops.append(b['bbox'][1])
            else:
                text_blocks.append(b['bbox'])
        limit = min(foot_tops + [footer - 12])
        drawings = [d['rect'] for d in page.get_drawings() if d['rect'].y1 < limit and d['rect'].y0 > 90]
        bottom = max([r[3] for r in text_blocks if r[3] < limit] + [r.y1 for r in drawings])
        free = int((limit - bottom - SAFETY) // ROW)
        if free <= 0:
            continue
        grids = []
        for i, (y, gid) in enumerate(markers):
            y_next = markers[i + 1][0] - 20 if i + 1 < len(markers) else limit
            rects = [r for r in (d['rect'] for d in page.get_drawings() if is_grid(d)) if y - 20 <= r.y0 < y_next]
            if rects:
                hoehe = round((max(r.y1 for r in rects) - min(r.y0 for r in rects)) / ROW)
                grund = hoehe - schon.get(gid, 0)
                grids.append([gid, hoehe, 0, max(round(grund * 1.5), 8) - schon.get(gid, 0)])   # Rest bis zum 2,5-fachen (mind. 8 Zeilen Zuwachs)
        for _ in range(free):
            # zuerst gleichmäßig bis zur Verdopplung; bleibt danach noch Platz (Seitenumbruch vor großer Aufgabe),
            # bekommen die Felder den Rest trotzdem – ein großes Antwortfeld ist besser als eine leere Fläche
            # Die letzte Seite wird mitgefüllt, solange das Budget steht; Deckel: höchstens 16 Zusatzzeilen je Feld,
            # sonst entstehen Riesenkästen für kurze Rechnungen
            offen = ([g for g in grids if g[2] < g[3]]
                     or [g for g in grids if g[2] + schon.get(g[0], 0) < 16])
            if not offen:
                break
            g = min(offen, key=lambda g: g[1] + g[2])
            g[2] += 1
        for gid, _, n, _ in grids:
            if n:
                add[gid] = add.get(gid, 0) + n
    return add


def budget():
    """Seiten, die das Arbeitsblatt höchstens haben darf – aus den Minuten der Einheit oder aus "seiten" in anpassung.json."""
    anp = json.load(open(_anp, encoding='utf-8')) if os.path.exists(_anp) else {}
    if 'seiten' in anp:
        return anp['seiten'] or None
    q = os.path.join(DIR, 'quelle.json')
    minuten = json.load(open(q, encoding='utf-8')).get('minuten') if os.path.exists(q) else None
    return round(minuten / MIN_PRO_SEITE) if minuten else None


extra_file = os.path.join(DIR, 'raster_extra.json')
_anp = os.path.join(DIR, 'anpassung.json')
_nur = json.load(open(_anp, encoding='utf-8')).get('nur') if os.path.exists(_anp) else None
DOCS = tuple(d for d in ('Arbeitsblatt', 'Übung') if not _nur or d in _nur)   # "nur" in anpassung.json: nur diese Blätter bauen
pdf_of = lambda name: glob.glob(os.path.join(DIR, f'{os.path.basename(unit)} * - {name}.pdf'))[0]
pages = lambda name: len(fitz.open(pdf_of(name)))

def merge(a, b):
    return {n: {k: a.get(n, {}).get(k, 0) + b.get(n, {}).get(k, 0) for k in set(a.get(n, {})) | set(b.get(n, {}))} for n in DOCS}


def write(e):
    json.dump(e, open(extra_file, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


# 1) Grundversion ohne Zusatzzeilen bauen und Seitenzahl merken
write({})
build()
base_pages = {n: pages(n) for n in DOCS}
extra = {n: {} for n in DOCS}
BUDGET = budget()
grenze = {n: (BUDGET if (n == 'Arbeitsblatt' and BUDGET) else base_pages[n] + WACHSTUM) for n in DOCS}
print('Grundversion:', base_pages, '· Budget Arbeitsblatt:', BUDGET, '· Grenze:', grenze)
if BUDGET and base_pages.get('Arbeitsblatt', 0) > BUDGET:
    print(f"  ⚠️ Der Inhalt allein braucht {base_pages['Arbeitsblatt']} Seiten – Budget {BUDGET}. Aufgaben kürzen!")

# 2) Bis zu drei Runden: freien Platz messen, Zeilen ergänzen; wächst ein Dokument um eine Seite, den Zuwachs
#    dieser Runde schrittweise zurücknehmen (nach dem Umbruch einer Runde ist oft auf anderen Seiten wieder Platz)
for runde in range(2):
    add = {n: measure(pdf_of(n), extra[n]) for n in DOCS}
    if not any(v for a in add.values() for v in a.values()):
        break
    for versuch in range(6):
        trial = merge(extra, add)
        write(trial)
        build()
        now = {n: pages(n) for n in DOCS}
        zu_lang = [n for n in DOCS if now[n] > grenze[n]]
        print(f'Runde {runde + 1}, Versuch {versuch + 1}: +{add} → Seiten {now}')
        if not zu_lang:
            extra = trial
            break
        for n in zu_lang:
            add[n] = {k: max(0, v - 1) for k, v in add[n].items()}
    else:
        write(extra)
        build()
        break
print('fertig:', extra)
