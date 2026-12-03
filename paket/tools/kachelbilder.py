"""Bildkacheln für Projekt-Abschnitte im Kursformat Tiles (format_tiles): eigene Grafiken, einheitlicher Stil, keine Lizenzfragen.

Stil: Farbverlauf in der Projektfarbe, dezente Leiterbahnen und Lichtschein, weißes Linien-Piktogramm, Buchstabe als runde Plakette
unten rechts. Das obere Drittel bleibt ruhig, dort legt Tiles den Kacheltitel darüber. Format 720 × 450 px (JPEG).

Nutzung im Bau-Skript:
    import sys; sys.path.insert(0, '<Projekt>/tools'); from kachelbilder import kachelbild, kontaktbogen, hochladen
    jpg = kachelbild('A', '#2e5597', 'pc', 'konzept/<Kurs>/bilder/kacheln/projekt_A.jpg')
    kontaktbogen([jpg, …], 'konzept/<Kurs>/bilder/kacheln/_kontaktbogen.png')   # erst ansehen bzw. der Lehrkraft zeigen
    hochladen(jpg, section=2)                                                     # Kachelfoto setzen (MOODLE_COURSE)
Kommandozeile:  python tools/kachelbilder.py <Ordner> A=pc:#2e5597@2 B=shop:#16a085@8 …  [--moodle]

Motive: siehe MOTIVE (pc, shop, chip, kamera, roboter, chat, mathe, schloss, netzwerk, server, wolke, blitz, ladung); motiv=None ergibt nur den
Hintergrund – so bekommen die Lerneinheiten eines Projekts dieselbe Farbe ohne Bild, mit ihrem Kürzel in der Plakette (z. B. „A2“) – neue Motive als SVG-Schnipsel
im Raum ca. 360 × 210 ergänzen; der Linienstil (weiß, 7 px, rund) wird geerbt, abweichende Werte nur überschreiben.
Gerendert wird mit Edge oder Chrome im Headless-Modus (MuPDF stellt Verläufe/Transparenz nicht zuverlässig dar), danach PyMuPDF.
Hochladen braucht upload_file mit tilephoto (local_coursebuilder ab 0.4.3 bzw. local_kikursbauer ab 1.1.0).
Wichtig: keine doppelten SVG-Attribute (z. B. zweimal fill) – sonst zeigt der Browser nur eine Fehlerseite.
"""
import base64
import os
import random
import subprocess
import sys
import time

W, H = 720, 450
LINIE = "fill='none' stroke='#fff' stroke-width='7' stroke-linecap='round' stroke-linejoin='round'"
SF = "fill='#fff' fill-opacity='.18'"          # Linie mit zarter Füllung
BROWSER = [os.environ.get('KACHEL_BROWSER', ''),
           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
           r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
           '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
           '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']


def _pins():
    out = ''
    for i in range(5):
        p = 22 + i * 21.5
        out += (f"<line x1='{60 + p}' y1='15' x2='{60 + p}' y2='35' stroke-width='5'/><line x1='{60 + p}' y1='165' x2='{60 + p}' y2='185' stroke-width='5'/>"
                f"<line x1='40' y1='{35 + p}' x2='60' y2='{35 + p}' stroke-width='5'/><line x1='190' y1='{35 + p}' x2='210' y2='{35 + p}' stroke-width='5'/>")
    return out


MOTIVE = {
    'pc': f"""<rect x='40' y='20' width='190' height='122' rx='12' {SF}/>
      <polyline points='62,110 95,85 120,98 150,60 175,75 208,40' stroke-width='6'/>
      <line x1='135' y1='142' x2='135' y2='168'/><line x1='95' y1='172' x2='175' y2='172'/>
      <rect x='255' y='18' width='62' height='154' rx='10' {SF}/>
      <line x1='270' y1='42' x2='302' y2='42' stroke-width='5'/><line x1='270' y1='58' x2='302' y2='58' stroke-width='5'/>
      <circle cx='286' cy='145' r='8' stroke-width='5'/>""",
    'shop': f"""<rect x='20' y='15' width='230' height='160' rx='12' {SF}/>
      <line x1='20' y1='45' x2='250' y2='45' stroke-width='5'/>
      <circle cx='40' cy='30' r='4' fill='#fff'/><circle cx='55' cy='30' r='4' fill='#fff'/><circle cx='70' cy='30' r='4' fill='#fff'/>
      <polyline points='60,75 80,75 98,135 200,135 215,90 88,90' stroke-width='6'/>
      <circle cx='108' cy='155' r='8' stroke-width='5'/><circle cx='190' cy='155' r='8' stroke-width='5'/>
      <rect x='272' y='60' width='56' height='112' rx='10' {SF}/><rect x='266' y='40' width='68' height='26' rx='6'/>
      <line x1='286' y1='100' x2='314' y2='100' stroke-width='5'/><line x1='300' y1='86' x2='300' y2='114' stroke-width='5'/>""",
    'chip': f"""<rect x='60' y='35' width='130' height='130' rx='14' {SF}/>
      <rect x='95' y='70' width='60' height='60' rx='8' stroke-width='5'/>{_pins()}
      <rect x='262' y='25' width='34' height='115' rx='17' {SF}/><circle cx='279' cy='158' r='24' {SF}/>
      <line x1='279' y1='70' x2='279' y2='150' stroke-width='9'/>
      <g transform='translate(330 40)'>{''.join(f"<line x1='0' y1='0' x2='0' y2='-22' stroke-width='4' transform='rotate({a})'/>" for a in range(0, 360, 60))}</g>""",
    'kamera': f"""<g transform='rotate(-12 150 80)'><rect x='60' y='45' width='160' height='70' rx='14' {SF}/>
      <polygon points='220,62 262,48 262,112 220,98' {SF}/><circle cx='110' cy='80' r='14' stroke-width='5'/></g>
      <polyline points='130,118 130,150 70,150'/><line x1='70' y1='130' x2='70' y2='170'/>
      <rect x='240' y='110' width='92' height='60' rx='10' {SF}/><rect x='332' y='128' width='10' height='24' rx='3' fill='#fff'/>
      <polyline points='292,118 276,142 294,142 280,164' stroke-width='6'/>""",
    'roboter': f"""<rect x='70' y='50' width='150' height='120' rx='26' {SF}/>
      <line x1='145' y1='50' x2='145' y2='22'/><circle cx='145' cy='16' r='9' fill='#fff'/>
      <circle cx='118' cy='102' r='14' fill='#fff'/><circle cx='172' cy='102' r='14' fill='#fff'/>
      <line x1='118' y1='140' x2='172' y2='140' stroke-width='6'/>
      <line x1='70' y1='100' x2='52' y2='100'/><line x1='220' y1='100' x2='238' y2='100'/>
      <path d='M255 30 h90 a14 14 0 0 1 14 14 v36 a14 14 0 0 1 -14 14 h-58 l-20 18 v-18 h-12 a14 14 0 0 1 -14 -14 v-36 a14 14 0 0 1 14 -14 z' {SF}/>
      <circle cx='282' cy='62' r='5' fill='#fff'/><circle cx='302' cy='62' r='5' fill='#fff'/><circle cx='322' cy='62' r='5' fill='#fff'/>
      <path d='M300 150 l6 14 14 6 -14 6 -6 14 -6 -14 -14 -6 14 -6 z' fill='#fff'/><path d='M40 160 l4 9 9 4 -9 4 -4 9 -4 -9 -9 -4 9 -4 z' fill='#fff'/>""",
    'chat': f"""<path d='M30 30 h170 a16 16 0 0 1 16 16 v56 a16 16 0 0 1 -16 16 h-120 l-30 26 v-26 h-20 a16 16 0 0 1 -16 -16 v-56 a16 16 0 0 1 16 -16 z' {SF}/>
      <line x1='55' y1='62' x2='180' y2='62' stroke-width='5'/><line x1='55' y1='86' x2='140' y2='86' stroke-width='5'/>
      <path d='M150 110 h150 a16 16 0 0 1 16 16 v44 a16 16 0 0 1 -16 16 h-14 v24 l-28 -24 h-108 a16 16 0 0 1 -16 -16 v-44 a16 16 0 0 1 16 -16 z' {SF}/>
      <circle cx='300' cy='60' r='34' {SF}/><line x1='325' y1='85' x2='352' y2='112' stroke-width='10'/>
      <line x1='190' y1='148' x2='280' y2='148' stroke-width='5'/>""",
    'schloss': f"""<path d='M120 95 v-30 a55 55 0 0 1 110 0 v30' stroke-width='9'/>
      <rect x='95' y='92' width='160' height='110' rx='16' {SF}/>
      <circle cx='175' cy='138' r='14' fill='#fff'/><line x1='175' y1='145' x2='175' y2='175' stroke-width='9'/>
      <path d='M285 40 l40 14 v34 c0 30 -18 48 -40 58 c-22 -10 -40 -28 -40 -58 v-34 z' {SF}/>
      <polyline points='268,92 282,106 306,78' stroke-width='6'/>""",
    'netzwerk': f"""<rect x='130' y='15' width='100' height='50' rx='10' {SF}/>
      <circle cx='150' cy='40' r='4' fill='#fff'/><circle cx='166' cy='40' r='4' fill='#fff'/><circle cx='182' cy='40' r='4' fill='#fff'/>
      <line x1='180' y1='65' x2='180' y2='100'/><line x1='70' y1='100' x2='290' y2='100'/>
      <line x1='70' y1='100' x2='70' y2='130'/><line x1='180' y1='100' x2='180' y2='130'/><line x1='290' y1='100' x2='290' y2='130'/>
      <rect x='35' y='130' width='70' height='50' rx='8' {SF}/><rect x='145' y='130' width='70' height='50' rx='8' {SF}/>
      <rect x='255' y='130' width='70' height='50' rx='8' {SF}/>""",
    'server': f"""<rect x='90' y='15' width='180' height='50' rx='10' {SF}/><rect x='90' y='75' width='180' height='50' rx='10' {SF}/>
      <rect x='90' y='135' width='180' height='50' rx='10' {SF}/>
      {''.join(f"<circle cx='115' cy='{40 + i * 60}' r='6' fill='#fff'/><line x1='190' y1='{40 + i * 60}' x2='245' y2='{40 + i * 60}' stroke-width='5'/>" for i in range(3))}""",
    'mathe': f"""<rect x='40' y='5' width='140' height='195' rx='16' {SF}/>
      <rect x='60' y='25' width='100' height='42' rx='6' stroke-width='5'/>
      <text x='150' y='56' text-anchor='end' font-family='Segoe UI, Arial, sans-serif' font-weight='700' font-size='26' fill='#fff' stroke='none'>0,25</text>
      {''.join(f"<rect x='{62 + c * 33}' y='{85 + r * 34}' width='24' height='22' rx='5' stroke-width='4'/>" for r in range(3) for c in range(3))}
      <text x='290' y='90' text-anchor='middle' font-family='Segoe UI, Arial, sans-serif' font-weight='800' font-size='60' fill='#fff' stroke='none'>10³</text>
      <text x='290' y='160' text-anchor='middle' font-family='Segoe UI, Arial, sans-serif' font-weight='700' font-size='32' fill='#fff' stroke='none'>U = R · I</text>""",
    'wolke': f"""<path d='M95 150 a40 40 0 0 1 4 -80 a60 60 0 0 1 112 -20 a45 45 0 0 1 64 42 a30 30 0 0 1 -6 58 z' {SF}/>
      <polyline points='180,175 180,105' stroke-width='6'/><polyline points='158,127 180,105 202,127' stroke-width='6'/>""",    'blitz': f"""<circle cx='110' cy='100' r='88' {SF}/>
      <polygon points='122,22 70,112 108,112 92,182 152,84 114,84 134,22' fill='#fff' stroke-width='4'/>
      <path d='M225 100 q22 -55 44 0 t44 0 t44 0' stroke-width='7'/>
      <line x1='225' y1='100' x2='357' y2='100' stroke-width='3' stroke-opacity='.6'/>""",
    'ladung': f"""<circle cx='85' cy='100' r='62' {SF}/><line x1='60' y1='100' x2='110' y2='100' stroke-width='10'/>
      <line x1='85' y1='75' x2='85' y2='125' stroke-width='10'/>
      <circle cx='285' cy='100' r='62' {SF}/><line x1='260' y1='100' x2='310' y2='100' stroke-width='10'/>
      <path d='M150 70 q35 -22 70 0' stroke-width='5'/><path d='M150 100 h70' stroke-width='5'/><path d='M150 130 q35 22 70 0' stroke-width='5'/>
      <polyline points='208,60 220,70 207,80' stroke-width='5'/><polyline points='208,90 220,100 208,110' stroke-width='5'/>
      <polyline points='207,120 220,130 208,140' stroke-width='5'/>""",
}


def _mische(hexf, weiss, t):
    r, g, b = (int(hexf[i:i + 2], 16) for i in (1, 3, 5))
    z = 255 if weiss else 0
    return '#%02x%02x%02x' % tuple(round(c + (z - c) * t) for c in (r, g, b))


def _leiterbahnen(seed):
    rnd, out = random.Random(seed), []
    for _ in range(9):
        x, y = rnd.randrange(0, W), rnd.randrange(130, H)
        pts = [(x, y)]
        for _ in range(3):
            if rnd.random() < .5:
                x += rnd.choice((-1, 1)) * rnd.randrange(40, 140)
            else:
                d = rnd.randrange(30, 90)
                x += rnd.choice((-1, 1)) * d
                y += rnd.choice((-1, 1)) * d
            pts.append((x, y))
        out.append("<polyline points='" + ' '.join(f'{a},{b}' for a, b in pts) + "' fill='none' stroke='#fff' stroke-opacity='.13' stroke-width='3'/>")
        out.append(f"<circle cx='{pts[-1][0]}' cy='{pts[-1][1]}' r='6' fill='none' stroke='#fff' stroke-opacity='.18' stroke-width='3'/>")
    return ''.join(out)


def svg(buchstabe, farbe, motiv):
    """SVG-Quelltext einer Kachel. motiv = Name aus MOTIVE oder eigener SVG-Schnipsel."""
    dunkel, hell = _mische(farbe, False, .35), _mische(farbe, True, .25)
    teil = MOTIVE.get(motiv, motiv) if motiv else ''           # ohne Motiv: nur Hintergrund (z. B. Lerneinheiten)
    groesse = 42 if len(buchstabe) == 1 else 32 if len(buchstabe) == 2 else 26
    plakette = (f"<circle cx='652' cy='390' r='38' fill='#fff'/><text x='652' y='405' text-anchor='middle' "
                f"font-family='Segoe UI, Arial, sans-serif' font-weight='800' font-size='{groesse}' fill='{dunkel}'>{buchstabe}</text>") if buchstabe else ''
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>"
            f"<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='{dunkel}'/>"
            f"<stop offset='.55' stop-color='{farbe}'/><stop offset='1' stop-color='{hell}'/></linearGradient>"
            f"<radialGradient id='l' cx='.8' cy='.15' r='.6'><stop offset='0' stop-color='#fff' stop-opacity='.28'/>"
            f"<stop offset='1' stop-color='#fff' stop-opacity='0'/></radialGradient></defs>"
            f"<rect width='{W}' height='{H}' fill='url(#g)'/><rect width='{W}' height='{H}' fill='url(#l)'/>"
            f"<circle cx='90' cy='400' r='120' fill='#fff' fill-opacity='.05'/><circle cx='640' cy='120' r='80' fill='#fff' fill-opacity='.06'/>"
            + _leiterbahnen(sum(map(ord, buchstabe + (motiv or '')[:8]))) +
            f"<g transform='translate(170 175) scale(1.05)' {LINIE}>{teil}</g>{plakette}</svg>")


def _browser():
    for b in BROWSER:
        if b and os.path.exists(b):
            return b
    sys.exit('Kein Edge/Chrome gefunden – Pfad in der Umgebungsvariable KACHEL_BROWSER angeben.')


def kachelbild(buchstabe, farbe, motiv, ziel_jpg):
    """buchstabe = Text der Plakette (1–3 Zeichen, '' = keine), motiv = Name aus MOTIVE, eigener SVG-Schnipsel oder None.
    Zeichnet die Kachel und speichert SVG, PNG und JPEG (720 × 450). Gibt den JPEG-Pfad zurück."""
    import fitz
    ziel_jpg = os.path.abspath(ziel_jpg)
    os.makedirs(os.path.dirname(ziel_jpg), exist_ok=True)
    basis = os.path.splitext(ziel_jpg)[0]
    open(basis + '.svg', 'w', encoding='utf-8').write(svg(buchstabe, farbe, motiv))
    png = basis + '.png'
    if os.path.exists(png):
        os.remove(png)
    subprocess.run([_browser(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    f'--window-size={W},{H}', f'--screenshot={png}', 'file:///' + (basis + '.svg').replace('\\', '/')],
                   capture_output=True, timeout=60)
    for _ in range(50):                      # der Browser schreibt den Screenshot erst kurz nach dem Beenden
        if os.path.exists(png) and os.path.getsize(png) > 1000:
            break
        time.sleep(0.2)
    time.sleep(0.3)
    open(ziel_jpg, 'wb').write(fitz.Pixmap(png).tobytes('jpeg', jpg_quality=90))
    return ziel_jpg


def kontaktbogen(dateien, ziel_png):
    """Alle Kacheln zu zweit nebeneinander – zum Ansehen, bevor hochgeladen wird."""
    import fitz
    zeilen = (len(dateien) + 1) // 2
    doc = fitz.open()
    seite = doc.new_page(width=2 * W + 30, height=zeilen * (H + 10) + 10)
    seite.draw_rect(seite.rect, color=None, fill=(1, 1, 1))
    for i, d in enumerate(dateien):
        x, y = 10 + (i % 2) * (W + 10), 10 + (i // 2) * (H + 10)
        seite.insert_image(fitz.Rect(x, y, x + W, y + H), filename=d)
    seite.get_pixmap(matrix=fitz.Matrix(.6, .6)).save(ziel_png)
    return ziel_png


def kachel(plakette, section, farbe, motiv=None, kurs=None):
    """Standard für jeden Abschnitt: Kachelbild zeichnen (konzept/<KURS>/bilder/kacheln/<plakette>.jpg) und als Kachelfoto
    setzen. Projekt-/Themenkachel mit Motiv, Lerneinheiten ohne Motiv in der Farbe ihres Projekts. Gibt den JPEG-Pfad zurück."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    kurs = kurs or os.environ.get('KURS', 'KURS')
    jpg = kachelbild(plakette, farbe, motiv, os.path.join(root, 'konzept', kurs, 'bilder', 'kacheln', f'{plakette or "start"}_{section}.jpg'))
    hochladen(jpg, section)
    print(f'  Kachelbild Abschnitt {section}: {os.path.basename(jpg)}')
    return jpg


def hochladen(jpg, section, course=None):
    """Setzt das Bild als Kachelfoto des Abschnitts (Kursformat Tiles)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mb
    course = course or mb.COURSE
    mb.call('local_coursebuilder_upload_file', {'filename': os.path.basename(jpg), 'tilephoto': True, 'courseid': course,
                                                 'section': section, 'filecontent': base64.b64encode(open(jpg, 'rb').read()).decode()})


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) < 2:
        sys.exit(__doc__)
    ordner, eintraege, bilder = args[0], args[1:], []
    for e in eintraege:                      # A=pc:#2e5597@2   ·   A1=-:#2e5597@3 (ohne Motiv)
        b, rest = e.split('=', 1)
        motiv, rest = rest.split(':', 1)
        farbe, abschnitt = (rest.split('@') + [''])[:2]
        bilder.append((kachelbild(b, farbe, None if motiv == '-' else motiv, os.path.join(ordner, f'projekt_{b}.jpg')), abschnitt))
    print(kontaktbogen([j for j, _ in bilder], os.path.join(ordner, '_kontaktbogen.png')))
    if '--moodle' in sys.argv:
        for j, abschnitt in bilder:
            hochladen(j, int(abschnitt))
            print('  Kachelfoto', os.path.basename(j), '→ Abschnitt', abschnitt)
