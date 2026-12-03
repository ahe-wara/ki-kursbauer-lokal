"""Erster Start: trägt den lokalen Kursbauer in Claude ein und legt den Arbeitsordner an.

    python claude_eintragen.py <Programmordner> <Datenordner> <Dokumente-Ordner>

Ändert ~/.claude.json (Claude Code) und %APPDATA%/Claude/claude_desktop_config.json (Claude-App), jeweils mit Sicherung.
Der Token wird nie ausgegeben.
"""
import json, os, re, shutil, sys

app, daten, dokumente = sys.argv[1:4]
token = open(os.path.join(daten, 'token.txt'), encoding='utf-8').read().strip()
port = os.environ.get('KB_PORT', '8642')
eintrag = {
    'type': 'stdio',
    'command': os.path.join(app, 'python', 'python.exe'),
    'args': [os.path.join(app, 'bridge', 'kursbauer_lokal.py')],
    'env': {'MOODLE_URL': f'http://127.0.0.1:{port}', 'MOODLE_TOKEN': token, 'KB_PORT': port,
            'KB_STARTER': os.path.join(app, 'KI-Kursbauer.exe')},
}


def eintragen(pfad, mit_typ=True, anlegen=False):
    if not os.path.exists(pfad):
        if not anlegen:
            return 'fehlt'
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        daten_json = {}
    else:
        shutil.copy2(pfad, pfad + '.vor_kursbauer')
        with open(pfad, encoding='utf-8') as f:
            inhalt = f.read().strip()
        daten_json = json.loads(inhalt) if inhalt else {}
    e = dict(eintrag)
    if not mit_typ:
        e.pop('type')
    daten_json.setdefault('mcpServers', {})['kikursbauer'] = e
    with open(pfad + '.neu', 'w', encoding='utf-8') as f:
        json.dump(daten_json, f, indent=2, ensure_ascii=False)
    os.replace(pfad + '.neu', pfad)
    return 'eingetragen'


home = os.environ.get('KB_TEST_HOME') or os.path.expanduser('~')   # KB_TEST_HOME nur für Tests
print('Claude Code:', eintragen(os.path.join(home, '.claude.json'), anlegen=True))
appdata = os.path.join(home, 'AppData', 'Roaming') if os.environ.get('KB_TEST_HOME') else \
    os.environ.get('APPDATA', os.path.join(home, 'AppData', 'Roaming'))
print('Claude-App:', eintragen(os.path.join(appdata, 'Claude', 'claude_desktop_config.json'), mit_typ=False, anlegen=True))

# Arbeitsordner: beim ersten Mal komplett. Nach einem Update werden nur unsere Teile aufgefrischt – Skills, tools/,
# Generator, Beispiele und der Abschnitt „Umgebung“ der CLAUDE.md. Eigene Dateien (konzept/, arbeitsblaetter/<Kurs>/,
# „Stand der Kurse“ in CLAUDE.md) bleiben unberührt.
quelle = os.path.join(app, 'arbeitsordner')
ziel = os.path.join(dokumente, 'KI-Kursbauer')
if not os.path.exists(ziel):
    shutil.copytree(quelle, ziel)
    print('Arbeitsordner angelegt:', ziel)
else:
    for teil in (os.path.join('.claude', 'skills'), 'tools', os.path.join('arbeitsblaetter', 'generator'),
                 os.path.join('arbeitsblaetter', 'BEISPIEL'), os.path.join('konzept', 'BEISPIEL'), 'LIESMICH.md'):
        q = os.path.join(quelle, teil)
        if os.path.isdir(q):
            shutil.copytree(q, os.path.join(ziel, teil), dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns('schule.json', 'logo.png'))   # Schulangaben der Lehrkraft behalten
        elif os.path.isfile(q):
            shutil.copy2(q, os.path.join(ziel, teil))
    neu = open(os.path.join(quelle, 'CLAUDE.md'), encoding='utf-8').read()
    alt_pfad = os.path.join(ziel, 'CLAUDE.md')
    alt = open(alt_pfad, encoding='utf-8').read() if os.path.exists(alt_pfad) else neu
    abschnitt = lambda t: re.search(r'^## Umgebung.*?(?=^## )', t, re.S | re.M)   # noqa: E731
    a, n = abschnitt(alt), abschnitt(neu)
    if a and n and a.group(0) != n.group(0):
        open(alt_pfad, 'w', encoding='utf-8').write(alt[:a.start()] + n.group(0) + alt[a.end():])
    print('Arbeitsordner aufgefrischt:', ziel)
