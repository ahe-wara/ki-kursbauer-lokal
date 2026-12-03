"""Folien-Infobücher (Standard für die Info einer Einheit) plus PDF-Knöpfe für Info und Arbeitsblatt.

Nutzung in einem Bau-Skript (Ordner konzept/<Kurs>/bauskripte/):
    set MOODLE_COURSE=<Kurs-ID>   und   set KURS=<Kursordner, z. B. FISI1>
    import sys; sys.path.insert(0, '<Projekt>/tools'); from folien import *
    ids = unit(SECTION, K, AUFGABE, None, None, None, AA_NAME, AA_INTRO, AA, ABGABE, ABGABE_TEXT, TEST, GIFT, LOESUNG)
    FOLIEN = [dict(t='Ausgangslage', p=['…', '…'], g=('a1_bild.png', 'Alt-Text'), m='Merksatz'), …]
    buch = einheit_folien(K, SECTION, ids['aa'], None, dauer=20, thema='Netzwerke', folien=FOLIEN)
    einheit_pdfs(K, SECTION, ids['aa'], ids['loesung'], buch, len(FOLIEN), dauer=20)

Bilder liegen in konzept/<Kurs>/bilder/folien/<Kürzel>/ (eigene Grafiken, z. B. mit zeichnen.py).
einheit_pdfs() erledigt den Rest: export_unit.py → folien_bilder.py → build_all.py (Word macht die PDFs) → Knopf
„📄 Folien als PDF“ im Buch und „📄 Info-Folien als PDF“ + „🖨️ Arbeitsblatt zum Ausdrucken“ im Arbeitsauftrag, Lösung (PDF)
oben in der verborgenen Musterlösung. Wiederholbar nach jeder Änderung.
"""
import glob
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mb import *  # noqa: F401,F403,E402
from mb import COURSE, add, call, contents, figure, folie, update, upload  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KURS = os.environ.get('KURS', 'KURS')
PAPIER = os.path.join(ROOT, 'arbeitsblaetter', KURS)
BILDER = os.path.join(ROOT, 'konzept', KURS, 'bilder', 'folien')
# Farbe je Projekt (erster Buchstabe des Kürzels) – gern an den Kursfahrplan anpassen
FARBEN = {'A': '#2e5597', 'B': '#16a085', 'C': '#d35400', 'D': '#b7950b', 'E': '#8e44ad', 'F': '#c0392b'}
EK = 'https://www.elektronik-kompendium.de/sites/'
# Standard-Blätter je Einheit (anpassung.json "nur"); Übung und Übungs-Lösung nur auf Wunsch dazunehmen
BLAETTER = ('Infoblatt', 'Arbeitsblatt', 'Arbeitsblatt - Lösung')
GENERATOR = os.path.join(ROOT, 'arbeitsblaetter', 'generator')
BOOK = lambda chapters: {'chapters': chapters}  # noqa: E731


def farbe(k):
    return FARBEN.get(k, FARBEN.get(k[:1], '#2e5597'))


def tab(kopf, zeilen, w=640):
    th = ''.join(f'<th>{h}</th>' for h in kopf)
    tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in z) + '</tr>' for z in zeilen)
    return (f"<table class='table table-sm table-bordered' style='max-width:{w}px;margin-bottom:0'><thead><tr>{th}</tr></thead>"
            f"<tbody>{tr}</tbody></table>")


def achtung(t):
    return f"<div style='background:#fdf2e9;border-left:5px solid #d35400;border-radius:8px;padding:8px 14px;margin-top:10px'>⚠️ <b>Achtung:</b> {t}</div>"


def weiterlesen(links, titel='Weiterlesen im Elektronik-Kompendium'):
    """links = [(Titel, URL)] – im Druck werden daraus QR-Codes."""
    li = ''.join(f"<li><a href='{u}' target='_blank'>{t}</a></li>" for t, u in links)
    return (f"<div style='border-left:4px solid #6c757d;background:#f8f9fa;padding:8px 14px;border-radius:6px;margin:6px 0'>"
            f"<b>🔗 {titel}</b><ul style='margin:4px 0 0'>{li}</ul></div>")


def pre(code):
    import html as _h
    return ("<pre style='background:#f4f6f8;border:1px solid #dde3ea;border-radius:6px;padding:10px 12px;font-size:.9em;"
            "white-space:pre-wrap;margin:0'>" + _h.escape(code, quote=False) + "</pre>")


def commons(urheber, seite, lizenz, url_lizenz=''):
    """Bildnachweis Wikimedia Commons für Bildunterschriften."""
    liz = f"<a href='{url_lizenz}' target='_blank'>{lizenz}</a>" if url_lizenz else lizenz
    return f"Bild: <a href='{seite}' target='_blank'>{urheber}</a>, {liz}, Wikimedia Commons"


def _intro(n, dauer, pdf=''):
    return (f"<p>Präsentation mit {n} Folien – im Unterricht gemeinsam ansehen (Browser mit F11 im Vollbild) oder selbst "
            f"Folie für Folie lesen (ca. {dauer} min). Gedruckt gibt es die Folien als Infoblatt.</p>{pdf}")


def infobuch(section, k, thema, folien, dauer, kicker=None, alte_info=(), vor_cmid=None):
    """folien = [dict(t=Titel, p=[Stichpunkte], g=(datei, alt[, Quelle])|None, m=Merke, x=Extra-HTML)].
    Wiederholbar: vorhandenes Buch wird aktualisiert. Alte Info-Seiten (cmids in alte_info) werden in „(alt) …“ umbenannt und
    verborgen – löschen kann nur die Lehrkraft."""
    name, fb, bildordner = f'📖 Info: {thema}', farbe(k), os.path.join(BILDER, k)
    have = {m['name']: m['id'] for m in contents(section)}
    for alt in alte_info:
        altname = next((n for n, i in have.items() if i == alt), None)
        if altname and not altname.startswith('(alt)'):
            update(alt, name='(alt) ' + altname, visible=False)
    have = {m['name']: m['id'] for m in contents(section)}
    kick = f'{kicker or k} · {thema}'
    platz = lambda f: {'title': f['t'], 'content': folie(kick, f['t'], f['p'], '', f.get('m', ''), f.get('x', ''), fb)}  # noqa: E731
    buch = have.get(name) or add(section, 'book', name, _intro(len(folien), dauer), BOOK([platz(f) for f in folien]))
    r = call('core_course_get_contents', {'courseid': COURSE, 'options': [{'name': 'cmid', 'value': str(buch)}]})
    vorhanden = sum(1 for s_ in r for m in s_['modules'] if m['id'] == buch for c in m.get('contents', [])
                    if c.get('filename') == 'index.html')
    if vorhanden < len(folien):
        update(buch, settings={'chapters': [platz(f) for f in folien[vorhanden:]]})
    elif vorhanden > len(folien):
        print(f'  ⚠️ Buch {buch} hat {vorhanden - len(folien)} Kapitel zu viel (in Moodle von Hand löschen)')
    kap = []
    for i, f in enumerate(folien):
        bild = ''
        if f.get('g'):
            quelle = f['g'][2] if len(f['g']) > 2 else 'eigene Grafik'
            bild = figure([(os.path.join(bildordner, f['g'][0]), f['g'][1], '100%')], quelle, {'cmid': buch, 'pagenum': i + 1}, maxh=520)
        kap.append({'pagenum': i + 1, 'title': f['t'], 'content': folie(kick, f['t'], f['p'], bild, f.get('m', ''), f.get('x', ''), fb)})
    update(buch, name=name, intro=_intro(len(folien), dauer), visible=True, settings={'chapters': kap})
    if vor_cmid:
        call('local_kikursbauer_move_module', {'cmid': buch, 'section': section, 'beforecmid': vor_cmid})
    _druck(k, kick, folien, fb, bildordner)
    print(f'  Info-Buch {k}: cmid {buch}, {len(folien)} Folien')
    return buch


def _druck(k, kick, folien, fb, bildordner):
    """Folien-Handout: dieselben Folien als HTML mit lokalen Bildern; Weiterlesen-Kasten entfällt (QR-Codes im Infoblatt)."""
    druck = []
    for f in folien:
        bild = ''
        if f.get('g'):
            quelle = f['g'][2] if len(f['g']) > 2 else 'eigene Grafik'
            uri = pathlib.Path(bildordner, f['g'][0]).as_uri()
            bild = (f"<figure style='margin:14px 0;text-align:center'><img src='{uri}' alt='{f['g'][1]}' style='max-width:100%;height:auto;"
                    f"max-height:520px'><figcaption style='font-size:.85em;color:#6c757d'>{quelle}</figcaption></figure>")
        x = re.sub(r"<div style='border-left:4px solid #6c757d[^>]*><b>🔗.*?</ul></div>", '', f.get('x', ''), flags=re.S)
        druck.append(folie(kick, f['t'], f['p'], bild, f.get('m', ''), x, fb))
    d = os.path.join(PAPIER, k)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'folien.html'), 'w', encoding='utf-8').write(
        "<!DOCTYPE html><html lang='de'><head><meta charset='utf-8'>"
        "<link rel='stylesheet' href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css'>"
        "<style>@page{size:210mm 420mm;margin:5mm}body{margin:0;font-size:15px}.folie{width:720px;break-after:page;break-inside:avoid;"
        "padding:2px}.folie figure img{max-height:360px!important;width:auto!important}a{color:#2e5597;text-decoration:none}</style>"
        "</head><body>" + ''.join(f"<div class='folie'>{h}</div>" for h in druck) + "</body></html>")


def links_aus_folien(folien):
    """Links der Weiterlesen-Kästen → QR-Codes im Infoblatt (anpassung.json)."""
    out = []
    for f in folien:
        for u, t in re.findall(r"<li><a href='([^']+)' target='_blank'>([^<]+)</a></li>", f.get('x', '')):
            out.append({'text': t, 'url': u})
    return out


def einheit_folien(k, section, aa, alt, dauer, thema, folien, vor=None):  # gibt die cmid des Buchs zurück
    """Folien-Infobuch einer Einheit bauen, „Info-Seite“ im Arbeitsauftrag anpassen, anpassung.json (nur Infoblatt) schreiben.
    vor = cmid, vor dem das Buch stehen soll (Standard: Arbeitsauftrag; bei Projektunterlagen deren cmid)."""
    print(f'== {k}')
    buch = infobuch(section, k, thema, folien, dauer, alte_info=(alt,) if alt else (), vor_cmid=vor or aa)
    page = next(p for p in call('mod_page_get_pages_by_courses', {'courseids': [COURSE]})['pages'] if p['coursemodule'] == aa)
    neu = page['content'].replace('von der Info-Seite', 'aus der Info').replace('Info-Seite', 'Info')
    if neu != page['content']:
        update(aa, settings={'content': neu})
        print('  Arbeitsauftrag: „Info-Seite“ → „Info“')
    p = os.path.join(PAPIER, k, 'anpassung.json')
    a = {'_hinweis': f'{k}: Infoblatt (Folien-Handout), Arbeitsblatt und Lösung. Folien aus dem Bau-Skript der Einheit.',
         'nur': list(BLAETTER), 'info': {'links': links_aus_folien(folien)}}
    if os.path.exists(p):                                   # vorhandene Papier-Anpassungen nicht überschreiben
        alt_a = json.load(open(p, encoding='utf-8'))
        vorhanden = alt_a.setdefault('info', {}).get('links', [])
        urls = {link['url'] for link in vorhanden}
        alt_a['info']['links'] = vorhanden + [link for link in a['info']['links'] if link['url'] not in urls]
        a = alt_a
    json.dump(a, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    return buch


def info_pdf(k, aa_cmid, buch, n_folien, dauer):
    """Infoblatt-PDF (Folien-Handout) in Arbeitsauftrag und Buchbeschreibung laden, Knöpfe einfügen (wiederholbar, Marker INFO-PDF)."""
    pdfs = glob.glob(os.path.join(PAPIER, k, '* - Infoblatt.pdf'))
    assert len(pdfs) == 1, pdfs
    import fitz
    seiten = len(fitz.open(pdfs[0]))
    datei = f'{k.lower()}_info_folien.pdf'
    href = upload(pdfs[0], datei, cmid=aa_cmid)
    page = next(p for p in call('mod_page_get_pages_by_courses', {'courseids': [COURSE]})['pages'] if p['coursemodule'] == aa_cmid)
    h = re.sub(r'<!--INFO-PDF-->.*?<!--/INFO-PDF-->', '', page['content'], flags=re.S)
    ende = h.index('</div>') + len('</div>')          # erster Kasten (Material)
    knopf = (f"<!--INFO-PDF--><p style='margin:10px 0 14px'><a href='{href}' target='_blank' class='btn btn-outline-secondary'>"
             f"📄 Info-Folien als PDF ({seiten} Seite{'n' if seiten != 1 else ''})</a></p><!--/INFO-PDF-->")
    update(aa_cmid, settings={'content': h[:ende] + knopf + h[ende:]})
    href_b = upload(pdfs[0], datei, cmid=buch, pagenum=0)
    update(buch, intro=_intro(n_folien, dauer, f"<!--INFO-PDF--><p><a href='{href_b}' target='_blank' class='btn btn-outline-secondary btn-sm'>"
                                               f"📄 Folien als PDF herunterladen ({seiten} Seite{'n' if seiten != 1 else ''})</a></p><!--/INFO-PDF-->"))
    print(f'  Info-PDF {k}: {os.path.basename(pdfs[0])}, {seiten} Seiten → Arbeitsauftrag {aa_cmid} und Buch {buch}')


def _knopf(cmid, marker, html_knopf):
    """Knopf unter den ersten Kasten (Material) einer Seite setzen bzw. ersetzen – wiederholbar über den Marker."""
    page = next(p for p in call('mod_page_get_pages_by_courses', {'courseids': [COURSE]})['pages'] if p['coursemodule'] == cmid)
    h = re.sub(rf'<!--{marker}-->.*?<!--/{marker}-->', '', page['content'], flags=re.S)
    m = re.search(r'<!--/INFO-PDF-->', h) or re.search(r'</div>', h)
    ende = m.end() if m else 0
    update(cmid, settings={'content': h[:ende] + f'<!--{marker}-->{html_knopf}<!--/{marker}-->' + h[ende:]})


def arbeitsblatt_pdf(k, aa_cmid, ml_cmid=None):
    """Arbeitsblatt-PDF als Knopf „🖨️ Arbeitsblatt zum Ausdrucken“ in den Arbeitsauftrag, die Lösung (PDF) oben in die
    verborgene Musterlösung. Wiederholbar (Marker AB-PDF / AB-LOESUNG)."""
    import fitz
    ab = [p for p in glob.glob(os.path.join(PAPIER, k, '* - Arbeitsblatt.pdf'))]
    assert len(ab) == 1, ab
    href = upload(ab[0], f'{k.lower()}_arbeitsblatt.pdf', cmid=aa_cmid)
    n = len(fitz.open(ab[0]))
    _knopf(aa_cmid, 'AB-PDF', f"<p style='margin:10px 0 14px'><a href='{href}' target='_blank' class='btn btn-outline-primary'>"
                              f"🖨️ Arbeitsblatt zum Ausdrucken (PDF, {n} Seite{'n' if n != 1 else ''})</a></p>")
    print(f'  Arbeitsblatt-PDF {k}: {n} Seiten → Arbeitsauftrag {aa_cmid}')
    loes = glob.glob(os.path.join(PAPIER, k, '* - Arbeitsblatt - Lösung.pdf'))
    if ml_cmid and loes:
        href = upload(loes[0], f'{k.lower()}_arbeitsblatt_loesung.pdf', cmid=ml_cmid)
        page = next(p for p in call('mod_page_get_pages_by_courses', {'courseids': [COURSE]})['pages'] if p['coursemodule'] == ml_cmid)
        h = re.sub(r'<!--AB-LOESUNG-->.*?<!--/AB-LOESUNG-->', '', page['content'], flags=re.S)
        update(ml_cmid, settings={'content': f"<!--AB-LOESUNG--><p><a href='{href}' target='_blank' class='btn btn-outline-secondary btn-sm'>"
                                             f"📄 Arbeitsblatt – Lösung (PDF)</a></p><!--/AB-LOESUNG-->" + h})
        print(f'  Lösungs-PDF {k} → Musterlösung {ml_cmid}')


def einheit_pdfs(k, section, aa, ml=None, buch=None, n_folien=None, dauer=20):
    """Standard nach dem Bau einer Einheit: Papierblätter erzeugen und als PDF-Knöpfe einbinden.
    Ablauf: export_unit.py → folien_bilder.py (bei Folienbuch) → build_all.py (Word erzeugt die PDFs) → info_pdf()
    (Knopf im Buch und im Arbeitsauftrag) → arbeitsblatt_pdf() (Knopf im Arbeitsauftrag, Lösung in die Musterlösung).
    Braucht Python mit PyMuPDF, Node.js, Chrome/Edge und Microsoft Word – der Installer „KI-Kursbauer Lokal“ bringt alles außer Word mit."""
    import subprocess
    env = dict(os.environ, MOODLE_COURSE=str(COURSE), KURS=KURS)
    einheit = f'{KURS}/{k}'

    def lauf(skript, *args):
        r = subprocess.run([sys.executable, skript, *args], cwd=GENERATOR, env=env, capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        print('  ' + (r.stdout.strip() or skript).replace('\n', '\n  '))
        if r.returncode:
            raise SystemExit(f'{skript} fehlgeschlagen:\n{r.stderr[-2000:]}')

    os.makedirs(os.path.join(PAPIER, k), exist_ok=True)
    p = os.path.join(PAPIER, k, 'anpassung.json')
    if not os.path.exists(p):
        json.dump({'_hinweis': f'{k}: Papier-Anpassungen (Skill arbeitsblatt-papier).', 'nur': list(BLAETTER)},
                  open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    lauf('export_unit.py', einheit, str(section))
    if os.path.exists(os.path.join(PAPIER, k, 'folien.html')):
        lauf('folien_bilder.py', einheit)
    lauf('build_all.py', einheit)
    if buch:
        info_pdf(k, aa, buch, n_folien, dauer)
    arbeitsblatt_pdf(k, aa, ml)
