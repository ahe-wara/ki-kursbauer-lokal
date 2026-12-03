"""Holt eine Lerneinheit aus Moodle und schreibt sie strukturiert nach arbeitsblaetter/<Kürzel>/quelle.json.

Aufruf:  set MOODLE_COURSE=<Kurs-ID>  →  python export_unit.py <KURS>/<Kürzel> <Abschnittsnummer>
         z. B.  python export_unit.py KURS/A1 2   (Ordner arbeitsblaetter/KURS/A1)
Die Selbsttest-Fragen liest das Skript aus arbeitsblaetter/<Kürzel>/selbsttest.gift (GIFT lässt sich über die
Webservice-Schnittstelle nicht zurücklesen).
"""
import html, json, os, re, sys, urllib.request
from html.parser import HTMLParser

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, '..', 'tools'))
import mb  # noqa: E402  (Adresse und Token wie in tools/mb.py)

COURSE = mb.COURSE
_tok = mb._TOKEN
call = mb.call
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿️]')


# ------------------------------------------------------------------ HTML → Blöcke
class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []


class Tree(HTMLParser):
    VOID = {'br', 'hr', 'img'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node('root', [])

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in self.VOID:
            self.cur = n

    def handle_endtag(self, tag):
        c = self.cur
        while c is not self.root and c.tag != tag:
            c = c.parent
        if c is not self.root:
            self.cur = c.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def runs(node, fmt=None, links=None):
    """Inline-Inhalt als Liste von [text, {b,i,sub,sup,code}] – <br> wird zu ['\\n', {}]."""
    fmt = fmt or {}
    out = []
    for ch in node.children:
        if isinstance(ch, str):
            t = EMOJI.sub('', ch)
            if t:
                out.append([t, dict(fmt)])
            continue
        f = dict(fmt)
        if ch.tag in ('b', 'strong'): f['b'] = True
        if ch.tag in ('i', 'em'): f['i'] = True
        if ch.tag in ('sub', 'sup', 'code'): f[ch.tag] = True
        if ch.tag == 'br':
            out.append(['\n', {}]); continue
        if ch.tag == 'small':
            f['small'] = True
        if ch.tag == 'a' and links is not None:
            links.append({'text': text_of(ch), 'url': ch.attrs.get('href', '')})
        out.extend(runs(ch, f, links))
    return out


def text_of(node):
    return ''.join(r[0] for r in runs(node)).strip()


def blocks(html_text):
    # Interaktive Elemente (Glühofen-Labor u. ä., <div id=… class='nolink'>…<script>…</script></div>) gehören nicht aufs Papier
    html_text = re.sub(r"<div id='[^']+' class='nolink'.*?</script></div>", '', html_text, flags=re.S)
    html_text = re.sub(r"<p><a class='btn btn-danger'[^>]*>🔬.*?</p>", '', html_text, flags=re.S)   # Knopf zur Labor-Seite (nur online)
    t = Tree(); t.feed(html_text)
    out, links = [], []

    def walk(parent):
        for n in parent.children:
            if isinstance(n, str):
                if n.strip():
                    out.append({'type': 'p', 'runs': [[EMOJI.sub('', n).strip(), {}]]})
                continue
            style = n.attrs.get('style', '')
            if n.tag in ('h3', 'h4'):
                title = ''.join(r[0] for r in runs(n) if not r[1].get('small')).strip()
                minutes = re.search(r'\((\d+)\s*min\)', text_of(n))
                out.append({'type': n.tag, 'text': title.rstrip(' ·'), 'minutes': int(minutes.group(1)) if minutes else None})
            elif n.tag == 'p':
                r = runs(n, links=links)
                txt = ''.join(x[0] for x in r).strip()
                if not txt:
                    continue
                if 'text-align:center' in style:
                    out.append({'type': 'formula', 'runs': r})
                elif txt.startswith(('Merke:', 'Tipp:', 'Achtung:')):
                    out.append({'type': 'box', 'runs': r})
                elif txt.startswith('Aufgaben in Anlehnung an:'):
                    out.append({'type': 'source', 'text': txt.split(':', 1)[1].strip()})
                elif txt.startswith(('Weiter geht es', 'Danach:')):
                    continue
                else:
                    out.append({'type': 'p', 'runs': r})
            elif n.tag in ('ul', 'ol'):
                out.append({'type': 'list', 'ordered': n.tag == 'ol',
                            'items': [runs(li, links=links) for li in n.children if not isinstance(li, str) and li.tag == 'li']})
            elif n.tag == 'table':
                rows = []
                for tr in iter_tag(n, 'tr'):
                    rows.append([{'runs': runs(td, links=links), 'head': td.tag == 'th'} for td in tr.children
                                 if not isinstance(td, str) and td.tag in ('td', 'th')])
                out.append({'type': 'table', 'rows': rows})
            elif n.tag == 'figure':
                imgs = []
                for img in iter_tag(n, 'img'):
                    w = re.search(r'max-width:(\d+)px', img.attrs.get('style', ''))
                    imgs.append({'datei': download(img.attrs.get('src', '')), 'breite': int(w.group(1)) if w else None})
                cap = [text_of(c) for c in iter_tag(n, 'figcaption')]
                out.append({'type': 'figure', 'images': [i for i in imgs if i['datei']], 'caption': cap[0] if cap else ''})
            elif n.tag == 'div' and 'Weiterlesen' in text_of(n):
                runs(n, links=WEITERLESEN)          # Kompendium-Kasten → nur QR-Codes, kein Fließtext
            elif n.tag == 'div' and 'dashed' in style:
                out.append({'type': 'image', 'text': re.sub(r'^\s*BILD HIER:\s*', '', text_of(n))})
            elif n.tag == 'div' and ('#f4f6f8' in style):
                txt = text_of(n)
                if txt.startswith('Zum Vertiefen'):
                    runs(n, links=links)
                elif txt.startswith('Material'):
                    runs(n, links=links)
                    out.append({'type': 'material', 'text': txt})
                else:
                    walk(n)
            elif n.tag in ('div', 'span'):
                walk(n)
            elif n.tag == 'pre':
                out.append({'type': 'pre', 'text': text_of(n)})

    walk(t.root)
    return out, links


WEITERLESEN = []
BILDER_DIR = None


def download(src):
    """Bild aus Moodle nach arbeitsblaetter/<Kürzel>/bilder/moodle/ laden; gibt den Pfad relativ zum Einheitsordner zurück."""
    if src.startswith('lokal:'):          # Druckfassung aus info_folien.html: Bild direkt aus konzept/<Kurs>/bilder
        name = src[6:]
        src = ''
    elif 'pluginfile.php' not in src:
        return None
    else:
        name = os.path.basename(src.split('?')[0])
    os.makedirs(BILDER_DIR, exist_ok=True)
    url = src + ('&' if '?' in src else '?') + 'token=' + _tok
    try:
        data = urllib.request.urlopen(url, timeout=120).read() if src else b''
    except Exception:
        data = b''
    if not data.startswith((b'\x89PNG', b'\xff\xd8')):
        # Bilder aus Seiten/Büchern liefert der Webservice nicht aus → lokale Kopie mit gleichem Namen suchen
        # (upload() speichert den Dateinamen kleingeschrieben)
        root = os.path.join(BASE, '..', 'konzept')   # sucht in allen Kursordnern unter konzept/
        hits = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if f.lower() == name.lower()]
        if not hits:
            print('  Bild nicht gefunden:', name)
            return None
        data = open(hits[0], 'rb').read()
    open(os.path.join(BILDER_DIR, name), 'wb').write(data)
    return 'bilder/moodle/' + name


def iter_tag(node, tag):
    for ch in node.children:
        if isinstance(ch, str):
            continue
        if ch.tag == tag:
            yield ch
        else:
            yield from iter_tag(ch, tag)


def by_task(bl):
    """Zerlegt Blöcke an h4-Überschriften (A1 · Titel)."""
    tasks, cur = [], None
    for b in bl:
        if b['type'] == 'h4':
            m = re.match(r'([A-ZÜ]\d+[a-z]?)\s*·\s*(.*)', b['text'])
            cur = {'nr': m.group(1) if m else b['text'], 'title': m.group(2) if m else '', 'minutes': b['minutes'], 'blocks': []}
            tasks.append(cur)
        elif cur is not None:
            cur['blocks'].append(b)
    return tasks


# ------------------------------------------------------------------ GIFT → Fragen
def parse_gift(text):
    qs = []
    for chunk in re.split(r'\n\s*\n', text.strip()):
        m = re.match(r'::(.*?)::(.*)\{(.*)\}\s*$', chunk.strip(), re.S)
        if not m:
            continue
        name, q, body = m.groups()
        body, _, feedback = body.partition('####')
        unesc = lambda s: re.sub(r'\\([:=~#{}])', r'\1', s).strip()
        q, feedback = unesc(q), unesc(feedback)
        body = body.strip()
        if body.startswith('#'):
            val = body[1:].split(':')[0]
            qs.append({'type': 'num', 'name': name, 'text': q, 'answer': val, 'feedback': feedback})
        elif body in ('T', 'F'):
            qs.append({'type': 'tf', 'name': name, 'text': q, 'answer': body == 'T', 'feedback': feedback})
        elif '->' in body:
            pairs = [p.strip().lstrip('=').split('->') for p in re.split(r'(?<!\\)=', body) if '->' in p]
            qs.append({'type': 'match', 'name': name, 'text': q, 'pairs': [[unesc(a), unesc(b)] for a, b in pairs], 'feedback': feedback})
        else:
            opts = []
            for part in re.findall(r'(?<!\\)([=~])((?:%-?[\d.]+%)?)((?:\\.|[^=~\\])*)', body):   # \= im Antworttext nicht trennen
                sign, weight, txt = part
                correct = sign == '=' or (weight and float(weight.strip('%')) > 0)
                txt, fb = (re.split(r'(?<!\\)#', txt, maxsplit=1) + [''])[:2]
                opts.append({'text': unesc(txt), 'correct': bool(correct), 'feedback': unesc(fb)})
            if not feedback:   # Rückmeldung pro Antwort (=Antwort#Feedback): die der richtigen Antwort als Erklärung nehmen
                feedback = ' '.join(re.sub(r'^Richtig\s*[–.!:-]?\s*', '', o['feedback']) for o in opts if o['correct'] and o['feedback'])
            qs.append({'type': 'mc', 'name': name, 'text': q, 'options': opts, 'feedback': feedback})
    return qs


# ------------------------------------------------------------------ Einheit exportieren
def main(kuerzel, section):
    global BILDER_DIR
    BILDER_DIR = os.path.join(BASE, kuerzel, 'bilder', 'moodle')
    mods = call('core_course_get_contents', {'courseid': COURSE, 'options': [
        {'name': 'excludecontents', 'value': '1'}, {'name': 'sectionnumber', 'value': str(section)}]})[0]['modules']
    pages = {p['coursemodule']: p for p in call('mod_page_get_pages_by_courses', {'courseids': [COURSE]})['pages']}
    labels = {l['coursemodule']: l for l in call('mod_label_get_labels_by_courses', {'courseids': [COURSE]})['labels']}
    find = lambda prefix: [m for m in mods if m['name'].startswith(prefix)]
    aufgabe = labels[find('Aufgabe')[0]['id']]['intro']
    # Info als Seite oder als Folienbuch (Buch: Name und Beschreibung aus der Kursübersicht)
    infos = [pages.get(m['id']) or {'name': m['name'], 'intro': m.get('description', ''), 'content': ''} for m in find('📖')]
    aa = pages[find('✏️')[0]['id']]
    loes = pages[find('🔑')[0]['id']]

    problem = re.search(r'Problemstellung:</b></p><p>(.*?)</p>', aufgabe, re.S)
    minutes = re.search(r'Bearbeitungsdauer:</b>\s*(\d+)', aufgabe)
    info_blocks, info_links = [], []
    folien = os.path.join(BASE, kuerzel, 'info_folien.html')
    if os.path.exists(folien):
        # Info als Folienbuch: Buchkapitel sind über den Webservice nicht lesbar → Druckfassung aus dem Bau-Skript
        b, l = blocks(open(folien, encoding='utf-8').read()); info_blocks += b; info_links += l
    else:
        for p in infos:
            b, l = blocks(p['content']); info_blocks += b; info_links += l
    aa_blocks, aa_links = blocks(aa['content'])
    lo_blocks, _ = blocks(loes['content'])
    gift_file = os.path.join(BASE, kuerzel, 'selbsttest.gift')
    data = {
        'kuerzel': os.path.basename(kuerzel),
        'titel': EMOJI.sub('', infos[0]['name']).split(':', 1)[-1].strip(),
        'minuten': int(minutes.group(1)) if minutes else None,
        'problem': html.unescape(re.sub(r'<[^>]+>', '', problem.group(1))).strip() if problem else '',
        'info_intro': html.unescape(re.sub(r'<[^>]+>', '', infos[0]['intro'])).strip(),
        'info': info_blocks, 'info_links': info_links,
        'weiterlesen': [l for i, l in enumerate(WEITERLESEN) if l['url'] not in [x['url'] for x in WEITERLESEN[:i]]],
        'aa_material': [b for b in aa_blocks if b['type'] == 'material'],
        'aufgaben': by_task(aa_blocks), 'aa_links': aa_links,
        'quellen': [b['text'] for b in aa_blocks if b['type'] == 'source'],
        'loesungen': {t['nr']: t['blocks'] for t in by_task(lo_blocks)},
        'fragen': parse_gift(open(gift_file, encoding='utf-8').read()) if os.path.exists(gift_file) else [],
    }
    os.makedirs(os.path.join(BASE, kuerzel), exist_ok=True)
    json.dump(data, open(os.path.join(BASE, kuerzel, 'quelle.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"{kuerzel}: {len(data['info'])} Info-Blöcke, {len(data['aufgaben'])} Aufgaben, {len(data['loesungen'])} Lösungen, "
          f"{len(data['fragen'])} Fragen, {len(info_links) + len(aa_links)} Links")


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))
