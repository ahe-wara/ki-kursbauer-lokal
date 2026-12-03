"""Direkter Zugriff auf Moodle über das Plugin local_kikursbauer (REST). Der Token wird nie ausgegeben.

Adresse und Token: Umgebungsvariablen MOODLE_URL und MOODLE_TOKEN – fehlen sie, werden die Werte des MCP-Servers
„kikursbauer“ aus ~/.claude.json genommen (eingerichtet mit `claude mcp add kikursbauer …`, siehe LIESMICH.md).

Nutzung in Bau-Skripten (Skill moodle-kurs):  set MOODLE_COURSE=<Kurs-ID>  →  import sys; sys.path.insert(0, 'tools'); from mb import *
"""
import base64, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kikursbauer_mcp import MoodleError, rest_call  # noqa: E402


def _aus_claude_json(schluessel):
    try:
        text = open(os.path.expanduser('~/.claude.json'), encoding='utf-8').read()
    except OSError:
        return ''
    m = re.search(r'"' + schluessel + r'"\s*:\s*"([^"]+)"', text)
    return m.group(1) if m else ''


_REST = (os.environ.get('MOODLE_URL') or _aus_claude_json('MOODLE_URL')).strip().rstrip('/')
_TOKEN = (os.environ.get('MOODLE_TOKEN') or _aus_claude_json('MOODLE_TOKEN')).strip()
if not _REST or not _TOKEN:
    sys.exit('MOODLE_URL/MOODLE_TOKEN nicht gefunden (Umgebungsvariablen oder MCP-Server „kikursbauer“ in ~/.claude.json)')
COURSE = int(os.environ.get('MOODLE_COURSE', '0'))   # Kurs-ID, z. B. set MOODLE_COURSE=12


def call(name, args):
    """Ruft eine Funktion des Dienstes „KI-Kursbauer“ auf. Alte Namen local_coursebuilder_* werden umgesetzt."""
    try:
        return rest_call(_REST, _TOKEN, name.replace('local_coursebuilder_', 'local_kikursbauer_'), args)
    except MoodleError as e:
        print('FEHLER bei', name, '->', str(e).replace(_TOKEN, '***')[:1500])
        sys.exit(1)


def contents(section):
    r = call('core_course_get_contents', {'courseid': COURSE, 'options': [
        {'name': 'excludecontents', 'value': '1'}, {'name': 'sectionnumber', 'value': str(section)}]})
    return r[0]['modules'] if r else []


def existing(section):
    return {m['name']: m['id'] for m in contents(section)}


def add(section, modname, name, intro='', settings=None, visible=True, gift=None):
    """Legt eine Aktivität an, wenn es in dem Abschnitt noch keine mit diesem Namen gibt. Gibt die cmid zurück."""
    have = existing(section)
    if name in have:
        print(f'  = {section}: {name} (schon vorhanden, cmid {have[name]})')
        return have[name]
    if modname != 'label':
        # Gleiche Aktivitätsnamen im Kurs verlinkt Moodles Autolink-Filter auf die falsche Aktivität (A1 → Buch von A2).
        inhalt = call('core_course_get_contents', {'courseid': COURSE, 'options': [{'name': 'excludecontents', 'value': '1'}]})
        gleich = [(s['section'], m['id']) for s in inhalt for m in s['modules'] if m['name'] == name and m['modname'] != 'label']
        if gleich:
            sys.exit(f'Name „{name}“ gibt es im Kurs schon (Abschnitt/cmid {gleich}). Kürzel der Einheit in den Namen, '
                     f'z. B. „📂 Projektunterlagen A1 – Firma“.')
    r = call('local_coursebuilder_add_module', {
        'courseid': COURSE, 'section': section, 'modname': modname, 'name': name, 'intro': intro,
        'settings': json.dumps(settings or {}, ensure_ascii=False), 'visible': visible})
    cmid = r['cmid']
    print(f'  + {section}: {name} -> cmid {cmid}')
    if gift:
        q = call('local_coursebuilder_add_quiz_questions', {'cmid': cmid, 'gift': gift})
        print(f'    {q.get("count")} Fragen importiert')
    return cmid


_PLUGINFILE = re.compile(r"https?://[^'\"\s]*?/(?:webservice/)?pluginfile\.php/\d+/[a-z_]+/[a-z_]+/(?:\d+/)?")


def pluginfile(html):
    """Beim Lesen über die Schnittstelle werden @@PLUGINFILE@@-Verweise zu Webservice-Links (nur mit Token abrufbar).
    Vor dem Zurückschreiben IMMER wieder in @@PLUGINFILE@@ umwandeln – sonst sehen Teilnehmende kaputte Bilder."""
    return _PLUGINFILE.sub('@@PLUGINFILE@@/', html) if isinstance(html, str) else html


def sections(items):
    for it in items:
        if 'summary' in it:
            it['summary'] = pluginfile(it['summary'])
    return call('local_coursebuilder_update_sections', {'courseid': COURSE, 'sections': items})


def update(cmid, **kw):
    if 'intro' in kw:
        kw['intro'] = pluginfile(kw['intro'])
    if 'settings' in kw and not isinstance(kw['settings'], str):
        s = dict(kw['settings'])
        if 'content' in s:
            s['content'] = pluginfile(s['content'])
        if 'chapters' in s:
            s['chapters'] = [dict(c, content=pluginfile(c.get('content'))) for c in s['chapters']]
        kw['settings'] = json.dumps(s, ensure_ascii=False)
    kw['cmid'] = cmid
    return call('local_coursebuilder_update_module', kw)


# ---------- HTML-Vorlagen aus dem Skill moodle-lerneinheit ----------
H5 = "<h5 style='color:#0f6cbf;border-bottom:1px solid #c9dcf0;padding-bottom:3px'>"


def aufgabe(dauer, voraus, problem, ziele, dod, review):
    li = lambda xs: '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
    return ("<div style='border-left:6px solid #0f6cbf;background:#eef5fc;padding:14px 18px;border-radius:8px'>"
            "<h4 style='margin-top:0'>📋 Aufgabe</h4>" + H5 + "Organisatorische Angaben</h5>"
            f"<p><b>Geschätzte Bearbeitungsdauer:</b> {dauer} min</p>"
            f"<p><b>Voraussetzungen (z. B. bereits erledigte Projekte):</b> {voraus}</p>"
            "<p><b>Pflicht- oder optionale Aufgabe:</b> Pflicht</p>" + H5 + "Fachliche Angaben</h5>"
            f"<p><b>Problemstellung:</b></p><p>{problem}</p><p><b>Lernziele:</b></p>{li(ziele)}"
            + H5 + "Qualitätskriterien</h5><p><b>Definition of Done:</b></p>"
            + li(dod + ['Selbsttest mit mindestens 80 % bestanden'])
            + f"<p><b>Review-Kriterien:</b></p>{li(review)}</div>")


def download_kasten(url, was, zusatz='Die Zugangsdaten nennt Ihnen die Lehrkraft.'):
    """Dezenter Download-Kasten im Stil der Weiterlesen-Boxen (ersetzt den LINK-HIER-Platzhalter, z. B. für VM-Downloads)."""
    return ("<div style='border-left:4px solid #1e8449;background:#f4faf7;padding:8px 14px;border-radius:6px;margin:14px 0'>"
            "<b>⬇️ Download</b><ul style='margin:4px 0 0'>"
            f"<li><a href='{url}' target='_blank' rel='noopener'>{was}</a>"
            + (f" <span style='color:#6c757d'>– {zusatz}</span>" if zusatz else '')
            + "</li></ul></div>")


def ph(text, icon='📷', label='BILD HIER'):
    return ("<div style='border:2px dashed #e67e22;background:#fff7ec;padding:8px 12px;border-radius:6px;margin:10px 0'>"
            f"{icon} <b>{label}:</b> {text}</div>")


def table(head, rows, width=720):
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return (f"<table class='table table-sm table-bordered' style='max-width:{width}px'>"
            + (f'<thead><tr>{h}</tr></thead>' if head else '') + f'<tbody>{b}</tbody></table>')


def link(url, text):
    return f"<a href='{url}' target='_blank'>{text}</a>"


def aa(material, kuerzel, tasks, schluss=None, ergebnis=None):
    erg = ergebnis or (f"Schreiben Sie Ihre Antworten in die <b>Abgabe {kuerzel}</b> (Online-Text) oder in ein Dokument, "
                       "das Sie dort hochladen.")
    body = ''.join(f"<h4>{t} <small>({m} min)</small></h4>{c}" for t, m, c in tasks)
    return ("<div style='background:#f4f6f8;padding:10px 14px;border-radius:6px'><p style='margin:0'>"
            f"<b>Material:</b> {material}<br><b>Ergebnis:</b> {erg}</p></div>" + body
            + (schluss or f"<hr><p>📤 Danach: Ergebnisse in der <b>Abgabe {kuerzel}</b> einreichen und zum Schluss den "
                          f"<b>Selbsttest {kuerzel}</b> machen.</p>"))


QUIZ = {'grade': 10, 'attempts': 0, 'questionsperpage': 1, 'preferredbehaviour': 'interactive', 'shuffleanswers': 1}
QUIZ_INTRO = '<p>10 Fragen mit Sofort-Feedback, beliebig oft wiederholbar. Ziel: mindestens 80 %.</p>'
QUIZ_INTRO_NUM = QUIZ_INTRO + ("<p>⚠️ Zahlen immer mit <b>Dezimalpunkt</b> eingeben, z. B. <code>0.25</code> statt "
                               "<code>0,25</code>.</p>")
ASSIGN = {'submissiontypes': ['onlinetext', 'file'], 'grade': 10}


def unit(section, k, a_label, info_name, info_intro, info_html, aa_name, aa_intro, aa_html,
         abgabe_name, abgabe_text, quiz_name, gift, loesung_html, numeric=True, extra=None):
    """Baut eine Lerneinheit in der festen Reihenfolge des Skills. info_name=None: ohne Info-Seite – das Folienbuch
    setzt einheit_folien() danach vor den Arbeitsauftrag."""
    print(f'== Abschnitt {section} ({k})')
    ids = {}
    ids['aufgabe'] = add(section, 'label', f'Aufgabe {k}', a_label)
    if info_name:   # None = Info kommt als Folienbuch (einheit_folien() aus tools/folien.py, Standard)
        ids['info'] = add(section, 'page', info_name, info_intro, {'content': info_html})
    for e in (extra or []):
        ids[e['name']] = add(section, e['modname'], e['name'], e.get('intro', ''), e.get('settings'))
    ids['aa'] = add(section, 'page', aa_name, aa_intro, {'content': aa_html})
    if abgabe_name:   # None = ohne Abgabe (z. B. Erwachsenenbildung)
        ids['abgabe'] = add(section, 'assign', abgabe_name, f'<p>{abgabe_text}</p>', ASSIGN)
    ids['quiz'] = add(section, 'quiz', quiz_name, QUIZ_INTRO_NUM if numeric else QUIZ_INTRO, QUIZ, gift=gift)
    ids['loesung'] = add(section, 'page', f'🔑 Musterlösung {k}', '<p>Wird von der Lehrkraft freigegeben.</p>',
                         {'content': loesung_html}, visible=False)
    return ids


# ---------- Bilder, Kachel-Icons, Kursfahrplan ----------
def weisser_grund(png, jpg, quality=88):
    """PNG mit Transparenz auf weißen Grund legen und als JPG speichern (sonst wird der Hintergrund schwarz)."""
    import fitz
    pix = fitz.Pixmap(png)
    doc = fitz.open(); page = doc.new_page(width=pix.width, height=pix.height)
    page.draw_rect(page.rect, color=None, fill=(1, 1, 1))
    page.insert_image(page.rect, filename=png)
    page.get_pixmap(alpha=False).save(jpg, jpg_quality=quality)
    return jpg


def upload(path, name=None, **target):
    """Datei hochladen. target: cmid=… | cmid=…, pagenum=… (Buchkapitel) | courseid=…, section=… (Abschnitt).
    Gibt den Platzhalter @@PLUGINFILE@@/name für <img src> in genau dieser Stelle zurück."""
    name = name or os.path.basename(path).lower().replace(' ', '_')
    r = call('local_coursebuilder_upload_file', {'filename': name, 'filecontent': base64.b64encode(open(path, 'rb').read()).decode(), **target})
    return r['placeholder']


def figure(imgs, caption, target, maxh=380):
    """imgs = [(pfad, alt, max-width)], caption inkl. Quelle, target wie bei upload()."""
    tags = ''.join(f"<img src='{upload(p, **target)}' alt='{alt}' style='max-width:{w};height:auto;max-height:{maxh}px;margin:4px'>"
                   for p, alt, w in imgs)
    return (f"<figure style='margin:14px 0;text-align:center'>{tags}<figcaption style='font-size:.85em;color:#6c757d'>{caption}"
            "</figcaption></figure>")


def bilder_einsetzen(html, ordner, **target):
    """Ersetzt Platzhalter {BILD:datei.png|Bildunterschrift} durch hochgeladene Bilder (eigene Grafiken) an genau dieser Stelle.
    target wie bei upload() (cmid=… oder cmid=…, pagenum=…). Ohne Platzhalter bleibt html unverändert."""
    def ersatz(m):
        datei, unterschrift = m.group(1).strip(), m.group(2).strip()
        return figure([(os.path.join(ordner, datei), unterschrift, '100%')], unterschrift + ' (eigene Grafik)', target, maxh=640)
    return re.sub(r'\{BILD:([^|}]+)\|([^}]+)\}', ersatz, html)


def cc(urheber, lizenz):
    return f'Foto/Grafik: {urheber}, Wikimedia Commons, {lizenz}'


def set_icons(icons):
    """icons = {Abschnittsnummer: 'television' | 'number_1' …}. format_tiles speichert Icons in einer eigenen Tabelle,
    formatoptions in update_sections wirken NICHT."""
    ids = {s['section']: s['id'] for s in call('core_course_get_contents', {'courseid': COURSE, 'options': [{'name': 'excludemodules', 'value': '1'}]})}
    for nr, icon in icons.items():
        call('format_tiles_set_image', {'courseid': COURSE, 'sectionid': ids[nr], 'image': icon, 'imagetype': 'tileicon'})
    return len(icons)


def flussdiagramm(schritte, farbe='#2e5597'):
    """Kästen mit Pfeilen statt <pre>-Pfeilketten. schritte = ['Sensor', '(WLAN)', 'Router', …]:
    Einträge in Klammern werden als Beschriftung über den Pfeil geschrieben, alle anderen als Kasten. Bricht auf schmalen Bildschirmen um."""
    box = (f"<span style='display:inline-block;border:2px solid {farbe};background:#fff;border-radius:8px;padding:6px 10px;"
           "font-weight:600;white-space:nowrap'>{}</span>")
    pfeil = ("<span style='display:inline-flex;flex-direction:column;align-items:center;color:#6c757d;font-size:.8em;line-height:1.1;"
             "margin:0 2px'><span>{}</span><span style='font-size:1.5em'>➜</span></span>")
    teile, label = [], None
    for s in schritte:
        if s.startswith('(') and s.endswith(')'):
            label = s[1:-1]
            continue
        if teile:
            teile.append(pfeil.format(label or '&nbsp;'))
        teile.append(box.format(s))
        label = None
    return ("<div style='display:flex;flex-wrap:wrap;align-items:center;gap:6px;background:#f4f6f9;border-radius:10px;"
            "padding:10px 12px;margin:10px 0'>" + ''.join(teile) + "</div>")


def folie(kicker, titel, punkte, bild='', merke_text='', extra='', farbe='#2e5597'):
    """Buchkapitel als Präsentationsfolie : große Überschrift, Stichpunkte links, Grafik rechts,
    darunter optional extra (Tabelle, Befehle, entscheidung()) und Merke. Alles Wesentliche steht AUF der Folie – kein Aufklappen
    (<details> ist im Editor nicht bearbeitbar) und keine „Folie x/y“-Nummern (veralten beim Einfügen). bild = HTML aus figure()."""
    li = ''.join(f"<li style='margin-bottom:.45em'>{p}</li>" for p in punkte)
    links = f"<ul style='font-size:1.15em;line-height:1.45;padding-left:1.2em;margin:0'>{li}</ul>" if punkte else ''
    inhalt = (f"<div class='row g-4 align-items-center'><div class='col-lg-5'>{links}</div><div class='col-lg-7'>{bild}</div></div>"
              if bild else links)
    m = (f"<div style='margin-top:16px;background:#eef3fb;border-left:5px solid {farbe};border-radius:8px;padding:8px 14px;"
         f"font-size:1.08em'>💡 <b>Merke:</b> {merke_text}</div>") if merke_text else ''
    x = f"<div style='margin-top:14px;font-size:1.05em'>{extra}</div>" if extra else ''
    return (f"<div style='background:#fff;border:1px solid #dde3ea;border-top:7px solid {farbe};border-radius:14px;padding:20px 28px 24px;"
            "box-shadow:0 3px 10px rgba(0,0,0,.08)'>"
            f"<div style='font-size:.78em;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:{farbe}'>{kicker}</div>"
            f"<h3 style='font-size:1.9em;font-weight:700;margin:4px 0 18px'>{titel}</h3>{inhalt}{x}{m}</div>")


def video(youtube_id, titel, urheber, dauer=''):
    """YouTube-Video responsiv einbetten (youtube-nocookie) mit Link als Rückfall und Quellenangabe."""
    url = f'https://www.youtube.com/watch?v={youtube_id}'
    d = f', {dauer}' if dauer else ''
    return ("<div style='max-width:720px;margin:10px auto'><div style='position:relative;padding-top:56.25%;border-radius:10px;overflow:hidden;"
            "box-shadow:0 2px 8px rgba(0,0,0,.15)'>"
            f"<iframe src='https://www.youtube-nocookie.com/embed/{youtube_id}' title='{titel}' style='position:absolute;inset:0;width:100%;height:100%;border:0' "
            "allow='accelerometer; encrypted-media; gyroscope; picture-in-picture' allowfullscreen loading='lazy'></iframe></div>"
            f"<p style='font-size:.85em;color:#6c757d;text-align:center;margin:6px 0 0'>▶️ {titel} – Video: {urheber}, YouTube{d} · "
            f"<a href='{url}' target='_blank'>auf YouTube öffnen</a></p></div>")


def entscheidung(schritte, frage, ja, nein, farbe='#2e5597'):
    """Ablauf mit Verzweigung: flussdiagramm(schritte + [frage]) und darunter zwei Zweige „ja“/„nein“.
    Nie „(ja)“/„(nein)“ in eine lineare flussdiagramm-Kette schreiben – das liest sich wie eine Folge."""
    zweig = ("<div style='display:flex;align-items:center;gap:8px;margin:4px 0 0 18px'>"
             "<span style='font-weight:700;color:{};min-width:48px'>{}</span><span style='font-size:1.4em;color:#6c757d'>➜</span>"
             f"<span style='display:inline-block;border:2px solid {farbe};background:#fff;border-radius:8px;padding:5px 10px;"
             "font-weight:600'>{}</span></div>")
    return ("<div style='background:#f4f6f9;border-radius:10px;padding:2px 0 10px;margin:10px 0'>"
            + flussdiagramm(schritte + [frage], farbe).replace('margin:10px 0', 'margin:0')
            + zweig.format('#1e8449', 'ja', ja) + zweig.format('#c0392b', 'nein', nein) + "</div>")


EBENEN = ('Sensoren + Aktoren / Feldebene', 'Edge Computing', 'Big Data / Cloud')


def ebenen_grafik(pfad, knoten, kanten, titel='', ebenen=EBENEN, spalte=330, hoehe_ebene=500):
    """Informationsflussdiagramm im Stil der Prüfungen: drei Ebenen NEBENEINANDER als Spalten –
    links Feldebene, Mitte Edge, rechts Cloud; Überschriften oben.
    knoten = {id: {'text': 'Transportbox', 'ebene': 0|1|2 (0 = Feldebene, 0.5 = auf der Grenze Feld/Edge), 'y': 250, 'typ': 'box'|'klein'}}
    'y' = senkrechte Lage in der Spalte (0 … hoehe_ebene). Tipp: Sensoren/Aktoren ('klein') auf ebene -0.25 bzw. 0.25 unter die Box setzen.
    kanten = [(von, nach, 'Bluetooth', 'beide'|'hin'[, 'gegenueber'])] – 'gegenueber' setzt die Beschriftung auf die andere Seite. Speichert PNG (weißer Grund) und gibt den Pfad zurück."""
    import fitz, math
    from html import escape
    top, kopf = (70 if titel else 20), 64
    breite, hoehe = 20 + 3 * spalte, top + kopf + hoehe_ebene + 20
    o = [f"<rect x='0' y='0' width='{breite}' height='{hoehe}' fill='#ffffff'/>"]
    if titel:
        o.append(f"<text x='20' y='42' font-family='Helvetica' font-size='24' font-weight='bold' fill='#222'>{escape(titel)}</text>")
    fills = ['#fdf5ec', '#f3f9f1', '#eef3fb']
    for i, name in enumerate(ebenen):
        x = 10 + i * spalte
        o.append(f"<rect x='{x}' y='{top}' width='{spalte}' height='{kopf + hoehe_ebene}' fill='{fills[i]}' stroke='#9aa5b1' stroke-width='1.5'/>")
        o.append(f"<line x1='{x}' y1='{top + kopf}' x2='{x + spalte}' y2='{top + kopf}' stroke='#9aa5b1' stroke-width='1.5'/>")
        teile = name.split(' / ')
        for j, teil in enumerate(teile):
            o.append(f"<text x='{x + spalte / 2}' y='{top + kopf / 2 + 6 + (j - (len(teile) - 1) / 2) * 22}' font-family='Helvetica' font-size='17' "
                     f"font-weight='bold' fill='#44505c' text-anchor='middle'>{escape(teil + (' /' if j < len(teile) - 1 else ''))}</text>")
    pos = {}
    for k, n in knoten.items():
        cx = 10 + (n['ebene'] + 0.5) * spalte
        cy = top + kopf + n['y']
        klein = n.get('typ') == 'klein'
        zeilen = n['text'].split('\n')
        hw = 55 if klein else max(80, 5 + 5 * max(len(z) for z in zeilen))
        hh = 11 * len(zeilen) if klein else 18 + 10 * len(zeilen)
        pos[k] = (cx, cy, hw, hh)
        if not klein:
            o.append(f"<rect x='{cx - hw}' y='{cy - hh}' width='{2 * hw}' height='{2 * hh}' rx='12' fill='#ffffff' stroke='#2e5597' stroke-width='2.5'/>")
        for j, z in enumerate(zeilen):
            yy = cy + (j - (len(zeilen) - 1) / 2) * (18 if klein else 21) + 6
            o.append(f"<text x='{cx}' y='{yy}' font-family='Helvetica' font-size='{15 if klein else 17}' "
                     f"font-weight='{'normal' if klein else 'bold'}' fill='#222' text-anchor='middle'>{escape(z)}</text>")

    def rand(p, dx, dy):
        x, y, hw, hh = p
        t = min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
        return x + dx * t, y + dy * t

    def pfeil(x1, y1, x2, y2):
        o.append(f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' stroke='#333' stroke-width='2'/>")
        a = math.atan2(y2 - y1, x2 - x1)
        pts = [(x2, y2), (x2 - 13 * math.cos(a - 0.4), y2 - 13 * math.sin(a - 0.4)), (x2 - 13 * math.cos(a + 0.4), y2 - 13 * math.sin(a + 0.4))]
        o.append("<polygon points='" + ' '.join(f'{px:.1f},{py:.1f}' for px, py in pts) + "' fill='#333'/>")

    for kante in kanten:
        von, nach, label, art = kante[:4]
        seite = -1 if len(kante) > 4 and kante[4] == 'gegenueber' else 1
        a, b = pos[von], pos[nach]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy)
        ux, uy = dx / l, dy / l
        nx, ny = -uy, ux
        x1, y1 = rand(a, dx, dy)
        x2, y2 = rand(b, -dx, -dy)
        x1, y1, x2, y2 = x1 + ux * 4, y1 + uy * 4, x2 - ux * 4, y2 - uy * 4
        if art == 'beide':
            pfeil(x1 + nx * 7, y1 + ny * 7, x2 + nx * 7, y2 + ny * 7)
            pfeil(x2 - nx * 7, y2 - ny * 7, x1 - nx * 7, y1 - ny * 7)
        else:
            pfeil(x1, y1, x2, y2)
        if label:
            w = 8 * len(label) + 12
            abst = 12 + abs(nx) * w / 2 + abs(ny) * 11   # Beschriftung neben die Doppelpfeile, nicht darauf
            mx, my = (x1 + x2) / 2 + seite * nx * abst, (y1 + y2) / 2 + seite * ny * abst
            o.append(f"<rect x='{mx - w / 2:.1f}' y='{my - 13:.1f}' width='{w}' height='22' rx='5' fill='#ffffff' stroke='#c0c7cf'/>")
            o.append(f"<text x='{mx:.1f}' y='{my + 3:.1f}' font-family='Helvetica' font-size='14' fill='#555' text-anchor='middle'>{escape(label)}</text>")
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{breite}' height='{hoehe}' viewBox='0 0 {breite} {hoehe}'>" + ''.join(o) + "</svg>"
    fitz.open(stream=svg.encode('utf-8'), filetype='svg')[0].get_pixmap(alpha=False).save(pfad)
    return pfad


RECHTE = ("© Materialien nur für die Teilnehmenden dieses Kurses und für Unterrichtszwecke (§ 60a UrhG), keine Weitergabe. "
          "Inhalte ohne Quellenangabe: von der Lehrkraft dieses Kurses. "
          "Fremde Quellen und Bildlizenzen stehen jeweils direkt an der Aufgabe oder am Bild. "
          "Die Materialien wurden mit KI-Unterstützung erstellt und von der Lehrkraft geprüft und verantwortet.")


def fahrplan(intro, start, projekte, hinweise, rechte=RECHTE, steps=None):
    """Kursfahrplan als Bootstrap-Karten.
    start = (icon, titel, minuten) oder None; projekte = [(icon, 'Projekt A', titel, kunde, farbe, [(kürzel, name, min)])]."""
    chip = ("<span style='display:inline-block;background:#fff;border:1px solid #d0d7e2;border-radius:20px;padding:4px 12px;"
            "margin:3px 0;white-space:nowrap'>{} <b>{}</b></span>")
    pill = lambda m: f"<span class='badge rounded-pill' style='background:#eef1f5;color:#495057;font-weight:600'>{m} min</span>"
    steps = steps or [('📋', 'Aufgabe'), ('📖', 'Info'), ('✏️', 'Arbeitsauftrag'), ('📤', 'Abgabe'), ('✅', 'Selbsttest')]
    kick = "font-size:.75em;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:"

    def card(icon, kicker, titel, kunde, col, units):
        mins = sum(u[2] for u in units)
        rows = ''.join(f"<li class='list-group-item d-flex align-items-center' style='padding:7px 14px'>"
                       f"<span style='display:inline-block;min-width:34px;font-weight:700;color:{col}'>{nr}</span>"
                       f"<span class='flex-grow-1'>{name}</span>{pill(m)}</li>" for nr, name, m in units)
        sub = f"<div style='font-size:.85em;color:#6c757d'>Kunde: {kunde}</div>" if kunde else ''
        return (f"<div class='col'><div class='card h-100 shadow-sm' style='border:0;border-top:5px solid {col};border-radius:10px'>"
                f"<div class='card-body' style='padding:12px 14px 8px;flex:0 0 auto'><div style='display:flex;align-items:center;gap:10px'>"
                f"<span style='font-size:1.8em;line-height:1'>{icon}</span><div><div style='{kick}{col}'>{kicker} · {len(units)} "
                f"{'Einheit' if len(units) == 1 else 'Einheiten'} · {mins // 45} Std.</div>"
                f"<div style='font-weight:700;font-size:1.05em'>{titel}</div>{sub}</div></div></div>"
                f"<ul class='list-group list-group-flush' style='border-top:1px solid #e9ecef'>{rows}</ul></div></div>")

    html = (f"<h3>🗺️ Kursfahrplan</h3><p>{intro}</p><div style='background:#f4f6f9;border-radius:10px;padding:10px 14px;margin:0 0 16px'>"
            + "<span style='color:#9aa5b5;margin:0 6px'>➜</span>".join(chip.format(i, t) for i, t in steps) + "</div>")
    if start:
        html += ("<div style='display:flex;align-items:center;gap:12px;border-left:5px solid #6c757d;background:#fff;"
                 "box-shadow:0 1px 3px rgba(0,0,0,.12);border-radius:10px;padding:10px 14px;margin:0 0 16px'>"
                 f"<span style='font-size:1.6em;line-height:1'>{start[0]}</span><div class='flex-grow-1'><div style='{kick}#6c757d'>Zum Start</div>"
                 f"<div style='font-weight:700'>{start[1]}</div></div>{pill(start[2])}</div>")
    html += ("<div class='row row-cols-1 row-cols-md-2 row-cols-xl-3 g-3' style='margin-bottom:16px'>" + ''.join(card(*p) for p in projekte)
             + "</div><div style='border-left:5px solid #2e5597;background:#eef3fb;border-radius:8px;padding:10px 16px'>"
             "<b>💡 Gut zu wissen</b><ul style='margin:6px 0 0;padding-left:20px'>" + ''.join(f'<li>{h}</li>' for h in hinweise) + "</ul></div>")
    if rechte:
        html += f"<p style='color:#8a94a3;font-size:.8em;margin-top:14px'>{rechte}</p>"
    return html
