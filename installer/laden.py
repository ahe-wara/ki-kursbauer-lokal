"""Lädt die Bausteine für den Windows-Installer nach installer/_bau/downloads und prüft Prüfsummen.

    python installer/laden.py

    python installer/laden.py --plugin       # nur prüfen, ob es beim Kollegen ein neueres Kursbauer-Plugin gibt
    python installer/laden.py --koreki       # Koreki-Check (Skill) von hilfe.koreki.org nach paket/ holen
    python installer/laden.py --quellen      # Quelltext der GPL-/AGPL-Binärteile → _bau/ausgabe/quellen (für das Release)

Versionen hier pflegen. Schon vorhandene Dateien mit passender Prüfsumme werden nicht erneut geladen.

Kursbauer-Plugin: Quelle ist der eigene Fork (KURSBAUER), festgelegt auf einen Tag mit Prüfsumme. Das Original liegt beim
Kollegen (KURSBAUER_QUELLE). Vor jedem neuen Installer prüft `plugin_neuigkeiten()`, ob es dort Neues gibt – dann den Fork
abgleichen („Sync fork“), neuen Tag setzen und KURSBAUER hier nachziehen. Eigene Zwischenstände: siehe LIESMICH.md.

Koreki-Check: Der Skill wird bei Koreki gepflegt (einzige Quelle) und hier nie von Hand bearbeitet. Vor jedem Release
`--koreki` laufen lassen und eine Änderung ganz normal committen; bauen.py meldet, wenn die Kopie im Paket veraltet ist.
"""
import hashlib, json, os, sys, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, '_bau', 'downloads')

# Kursbauer-Plugin: eigener Fork, Tag, Commit des Tags, sha256 des GitHub-Archivs
KURSBAUER = {'repo': 'ahe-wara/moodle-local_kikursbauer', 'tag': 'v1.2.0',
             'commit': '97867395b19bb619933b2f1899a3bc810f948500',
             'sha256': '2b6c8744698af55e210064e9aa93b9c8c2c84236bae7580cfe11ccd9dcd13fc4'}
KURSBAUER_QUELLE = 'AndreasFranzSchweizer/moodle-local_kikursbauer'
KURSBAUER_ZIP = f"local_kikursbauer-{KURSBAUER['tag']}.zip"
KURSBAUER_ORDNER = f"moodle-local_kikursbauer-{KURSBAUER['tag'].lstrip('v')}/"   # Wurzelordner im Archiv

# Werkzeuge, die aus der Bau-Umgebung übernommen werden – bauen.py prüft, dass genau diese Versionen installiert sind
PYTHON_PAKETE = {'PyMuPDF': '1.28.0', 'numpy': '2.5.0'}
NODE_VERSION = '24.16.0'

# Quelltext zu mitgelieferten Binärdateien unter GPL/AGPL (Moodle, Tiles und das Plugin sind PHP und liegen als Quelltext bei)
QUELLEN = {
    'mariadb-11.4.9.tar.gz': ('https://archive.mariadb.org/mariadb-11.4.9/source/mariadb-11.4.9.tar.gz', None, None),
    'pymupdf-1.28.0.tar.gz': ('https://files.pythonhosted.org/packages/8e/e9/6d6c5d6c0a3551bffd47681a6240caf941727f195b45593cf20ab36f018f/pymupdf-1.28.0.tar.gz',
                              'sha256', None),   # Prüfsumme kommt von PyPI, siehe pypi_sha256()
}

# Name: (URL, Prüfsummen-Art, Prüfsumme oder URL der Prüfsumme oder None)
DATEIEN = {
    'moodle-latest-501.zip': ('https://packaging.moodle.org/stable501/moodle-latest-501.zip',
                              'sha256', 'https://packaging.moodle.org/stable501/moodle-latest-501.zip.sha256'),
    'langpack-de-501.zip': ('https://packaging.moodle.org/langpack/5.1/de.zip', None, None),
    'format_tiles-2026012570.zip': ('https://marketplace.moodle.com/api/plugins/format_tiles/versions/2026012570/download', None, None),
    'php-8.4.28-Win32-vs17-x64.zip': ('https://downloads.php.net/~windows/releases/php-8.4.28-Win32-vs17-x64.zip',
                                      'sha256', '59ccaa095d0f0c3fbb9f7e2bfd86713ebac032d5783cc22bc8934e2285629999'),
    'httpd-2.4.71-261112-Win64-VS18.zip': ('https://www.apachelounge.com/download/VS18/binaries/httpd-2.4.71-261112-Win64-VS18.zip', None, None),
    'mariadb-11.4.9-winx64.zip': ('https://downloads.mariadb.org/rest-api/mariadb/11.4.9/mariadb-11.4.9-winx64.zip',
                                  'sha256', '802f9f40a9dca774a3ba62f39c21093942954f178d6d7d458dc51453929bcdda'),
    'python-3.14.10-embed-amd64.zip': ('https://www.python.org/ftp/python/3.14.10/python-3.14.10-embed-amd64.zip', None, None),
    KURSBAUER_ZIP: (f"https://github.com/{KURSBAUER['repo']}/archive/refs/tags/{KURSBAUER['tag']}.zip",
                    'sha256', KURSBAUER['sha256']),
    f'node-{NODE_VERSION}-LICENSE.txt': (f'https://raw.githubusercontent.com/nodejs/node/v{NODE_VERSION}/LICENSE', None, None),
    'innosetup-7.1.1-x64.exe': ('https://github.com/jrsoftware/issrc/releases/download/is-7_1_1/innosetup-7.1.1-x64.exe', None, None),
}
# Koreki-Check: Skill zur Korrigierbarkeit von Klassenarbeiten, gepflegt bei Koreki
KOREKI_CHECK_URL = 'https://hilfe.koreki.org/downloads/koreki-klassenarbeit-check/SKILL.md'
KOREKI_CHECK_DATEI = os.path.join(os.path.dirname(HIER), 'paket', '.claude', 'skills', 'koreki-klassenarbeit-check', 'SKILL.md')
UA = {'User-Agent': 'KI-Kursbauer-Installer-Bau/1.0'}


def hole(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600)


def sha256(pfad):
    h = hashlib.sha256()
    with open(pfad, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def soll(art, wert):
    if not art:
        return None
    if wert.startswith('http'):
        return hole(wert).read().decode().replace('=', ' ').split()[-1].strip().lower()
    return wert.lower()


def _api(pfad):
    return json.load(hole('https://api.github.com/' + pfad))


def plugin_neuigkeiten():
    """Vergleicht den festgelegten Stand mit dem Original beim Kollegen. Gibt eine Liste von Meldungen zurück
    (leer = nichts Neues). Ohne Netz: eine Meldung, dass nicht geprüft werden konnte."""
    try:
        vgl = _api(f"repos/{KURSBAUER_QUELLE}/compare/{KURSBAUER['commit']}...main")
        tags = [t['name'] for t in _api(f'repos/{KURSBAUER_QUELLE}/tags')]
    except Exception as e:                       # kein Netz, API-Grenze …
        return [f'Kursbauer-Plugin: konnte nicht beim Kollegen nachsehen ({e}).']
    meldungen = []
    if vgl.get('ahead_by'):
        meldungen.append(f"Kursbauer-Plugin: beim Kollegen {vgl['ahead_by']} neue Commit(s) seit {KURSBAUER['tag']}:")
        meldungen += [f"  - {c['commit']['committer']['date'][:10]} {c['commit']['message'].splitlines()[0]}"
                      for c in vgl.get('commits', [])[-10:]]
    neuer = tags[:tags.index(KURSBAUER['tag'])] if KURSBAUER['tag'] in tags else tags[:1]
    if neuer:
        meldungen.append(f"Kursbauer-Plugin: neuere Version(en) beim Kollegen: {', '.join(neuer)}")
    if meldungen:
        meldungen.append('→ Fork abgleichen (Sync fork), Tag setzen, KURSBAUER in laden.py nachziehen – oder bewusst beim Stand bleiben.')
    return meldungen


def koreki_check(schreiben=False):
    """Vergleicht die Kopie im Paket mit der aktuellen Fassung bei Koreki; mit schreiben=True wird sie ersetzt.
    Gibt (veraltet, Meldung) zurück; ohne Netz gilt die Kopie als nicht veraltet."""
    try:
        neu = hole(KOREKI_CHECK_URL).read().decode('utf-8').replace('\r\n', '\n')
    except Exception as e:                       # kein Netz …
        return False, f'Koreki-Check: konnte nicht bei Koreki nachsehen ({e}).'
    if not neu.startswith('---\nname: koreki-klassenarbeit-check'):
        raise SystemExit(f'Koreki-Check: unerwarteter Inhalt unter {KOREKI_CHECK_URL} – nichts übernommen.')
    alt = open(KOREKI_CHECK_DATEI, encoding='utf-8').read() if os.path.exists(KOREKI_CHECK_DATEI) else None
    if alt == neu:
        return False, 'Koreki-Check: Kopie im Paket ist aktuell.'
    if not schreiben:
        return True, 'Koreki-Check: bei Koreki gibt es eine neuere Fassung → python installer/laden.py --koreki, dann committen.'
    os.makedirs(os.path.dirname(KOREKI_CHECK_DATEI), exist_ok=True)
    with open(KOREKI_CHECK_DATEI, 'w', encoding='utf-8', newline='\n') as f:
        f.write(neu)
    return True, f"Koreki-Check: {'neu angelegt' if alt is None else 'aktualisiert'} – Änderung prüfen (git diff) und committen."


def pypi_sha256(paket, version):
    d = json.load(hole(f'https://pypi.org/pypi/{paket}/{version}/json'))
    return next(u['digests']['sha256'] for u in d['urls'] if u['packagetype'] == 'sdist')


def main():
    if '--koreki' in sys.argv:
        print(koreki_check(schreiben=True)[1])
        return
    if '--plugin' in sys.argv:
        print(chr(10).join(plugin_neuigkeiten()) or f"Kursbauer-Plugin: {KURSBAUER['tag']} ist aktuell (nichts Neues beim Kollegen).")
        return
    ziel, liste = ZIEL, DATEIEN
    if '--quellen' in sys.argv:
        ziel = os.path.join(HIER, '_bau', 'ausgabe', 'quellen')
        liste = {n: (u, a, w or (pypi_sha256('PyMuPDF', PYTHON_PAKETE['PyMuPDF']) if n.startswith('pymupdf') else None))
                 for n, (u, a, w) in QUELLEN.items()}
    os.makedirs(ziel, exist_ok=True)
    fehler = 0
    for name, (url, art, wert) in liste.items():
        pfad = os.path.join(ziel, name)
        erwartet = soll(art, wert)
        if os.path.exists(pfad) and (erwartet is None or sha256(pfad) == erwartet):
            print(f'vorhanden  {name}')
            continue
        print(f'lade       {name} …', flush=True)
        with hole(url) as r, open(pfad + '.teil', 'wb') as f:
            while block := r.read(1 << 20):
                f.write(block)
        os.replace(pfad + '.teil', pfad)
        ist = sha256(pfad)
        if erwartet and ist != erwartet:
            print(f'FEHLER     {name}: Prüfsumme {ist} statt {erwartet}')
            fehler += 1
        else:
            print(f'ok         {name}  {os.path.getsize(pfad)/1e6:.1f} MB  sha256 {ist[:16]}…' + (' (geprüft)' if erwartet else ''))
    sys.exit(1 if fehler else 0)


if __name__ == '__main__':
    main()
