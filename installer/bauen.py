"""Baut den Windows-Installer „KI-Kursbauer Lokal“: Moodle 5.1 + Kursbauer + Koreki-Plugin + Tiles, vorinstalliert.

    python installer/laden.py                # Bausteine laden (einmal)
    python installer/bauen.py entpacken      # Programmordner _bau/app zusammenstellen
    python installer/bauen.py vorinstallieren   # Moodle einmal installieren → _bau/app/vorlage
    python installer/bauen.py starter        # KI-Kursbauer.exe kompilieren
    python installer/bauen.py installer      # Setup-Datei mit Inno Setup bauen
    python installer/bauen.py alle
    python installer/bauen.py werkzeuge      # nur Python-Pakete, Node, Arbeitsordner, Lizenzen auffrischen
    python installer/bauen.py plugin-zip     # local_kikursbauer.zip für Schulen mit eigenem Moodle

Nur Windows. Ports beim Bauen wie später: Moodle 8642, Datenbank 3342.
"""
import os, re, shutil, subprocess, sys, time, zipfile, socket, glob
import laden

HIER = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
ROOT = os.path.dirname(HIER)                 # Wurzel des Repos
PAKET = ROOT + '/paket'                      # Arbeitsordner-Vorlage (Skills, tools, Generator)
LOKAL = HIER + '/lokal'                      # nicht im Git: eigenes Schullogo (logo.png) und schule.json
DL = HIER + '/_bau/downloads'
APP = HIER + '/_bau/app'
VORLAGE = HIER + '/_bau/vorlage'   # vorinstallierte Daten; im Installer unter {app}\vorlage
PORT, DBPORT = 8642, 3342
BAU_ROOT, BAU_DB = 'kursbauer-bau-root', 'kursbauer-bau'
VC_DLLS = ['vcruntime140.dll', 'vcruntime140_1.dll', 'msvcp140.dll', 'msvcp140_1.dll', 'msvcp140_2.dll',
           'msvcp140_atomic_wait.dll']
PHP_EXT = ['curl', 'fileinfo', 'gd', 'intl', 'mbstring', 'mysqli', 'openssl', 'sodium', 'zip', 'exif', 'soap']
NO_WINDOW = 0x08000000


def entpacke(zipname, ziel, praefix='', weg=()):
    """Entpackt die Einträge unter `praefix` nach `ziel` (ohne das Präfix) und lässt Pfade mit `weg` aus."""
    with zipfile.ZipFile(f'{DL}/{zipname}') as z:
        for info in z.infolist():
            name = info.filename
            if not name.startswith(praefix) or name == praefix:
                continue
            rel = name[len(praefix):]
            if any(rel.startswith(w) or rel.endswith(w) for w in weg):
                continue
            pfad = os.path.join(ziel, rel)
            if info.is_dir():
                os.makedirs(pfad, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(pfad), exist_ok=True)
            with z.open(info) as q, open(pfad, 'wb') as f:
                shutil.copyfileobj(q, f)


def php_ini():
    basis = open(APP + '/php/php.ini-production', encoding='utf-8').read()
    zusatz = ['', '; ===== KI-Kursbauer =====', 'extension_dir = "${KB_APP}/php/ext"']
    zusatz += [f'extension={e}' for e in PHP_EXT]
    zusatz += ['zend_extension=opcache',
               'opcache.enable=1', 'opcache.enable_cli=0', 'opcache.memory_consumption=192',
               'opcache.max_accelerated_files=20000', 'opcache.revalidate_freq=60',
               'memory_limit=512M', 'max_execution_time=300', 'max_input_time=300', 'max_input_vars=5000',
               'post_max_size=256M', 'upload_max_filesize=256M', 'date.timezone=Europe/Berlin',
               'curl.cainfo="${KB_APP}/php/cacert.pem"', 'openssl.cafile="${KB_APP}/php/cacert.pem"',
               'display_errors=Off', 'log_errors=On', 'error_log="${KB_DATA}/logs/php_fehler.log"',
               'session.gc_probability=0', 'realpath_cache_size=4096K', '']
    open(APP + '/php/php.ini', 'w', encoding='utf-8').write(basis + '\n'.join(zusatz))


def cacert():
    """Stammzertifikate aus dem Windows-Speicher als PEM (PHP unter Windows bringt keine mit).

    Nur öffentliche Wurzeln: was Windows Update in AuthRoot gelegt hat, plus Microsofts eigene. Zertifikate, die
    Programme oder der Rechner selbst angelegt haben (TIA-Portal, WinCC, Rechnername …), bleiben draußen – sie verraten
    den Bau-Rechner, und die Kollegen-Rechner sollen ihnen nicht vertrauen."""
    ps = ("$a=@{}; Get-ChildItem Cert:\\LocalMachine\\AuthRoot | ForEach-Object { $a[$_.Thumbprint]=1 }; "
          "$o=@(); Get-ChildItem Cert:\\LocalMachine\\Root | Where-Object { $a.ContainsKey($_.Thumbprint) -or "
          "$_.Subject -match 'O=Microsoft Corporation|DC=microsoft|O=MSFT' } | ForEach-Object { "
          "$o += '# ' + $_.Subject; "
          "$o += '-----BEGIN CERTIFICATE-----'; "
          "$o += [Convert]::ToBase64String($_.RawData, 'InsertLineBreaks'); "
          "$o += '-----END CERTIFICATE-----' }; $o -join \"`n\"")
    pem = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, check=True).stdout
    rechner = socket.gethostname().lower()
    if rechner in pem.lower():
        sys.exit(f'cacert.pem enthält den Rechnernamen {rechner} – Filter prüfen')
    open(APP + '/php/cacert.pem', 'w', encoding='utf-8', newline='\n').write(pem.replace('\r', ''))
    return pem.count('BEGIN CERTIFICATE')


def schritt_entpacken():
    if os.path.exists(APP):
        print('lösche altes _bau/app …')
        shutil.rmtree(APP)
    os.makedirs(APP)
    print('Apache …');  entpacke('httpd-2.4.71-261112-Win64-VS18.zip', APP + '/apache', 'Apache24/',
                                 weg=('manual/', 'include/', 'lib/', 'htdocs/', 'cgi-bin/', 'error/', '.pdb'))
    print('PHP …');     entpacke('php-8.4.28-Win32-vs17-x64.zip', APP + '/php', weg=('dev/', '.pdb'))
    print('MariaDB …'); entpacke('mariadb-11.4.9-winx64.zip', APP + '/mariadb', 'mariadb-11.4.9-winx64/',
                                 weg=('mysql-test/', 'sql-bench/', 'include/', 'lib/libmariadb', 'lib/mysqlclient',
                                      'lib/mariadbclient', 'lib/mysqlservices', '.pdb', 'data/'))
    print('Python …');  entpacke('python-3.14.10-embed-amd64.zip', APP + '/python')
    print('Moodle …');  entpacke(laden.MOODLE_ZIP, APP + '/moodle', 'moodle/',
                                 weg=('.github/', 'node_modules/'))
    print('Tiles …');   entpacke('format_tiles-2026012570.zip', APP + '/moodle/public/course/format/tiles', 'tiles/')
    print('Kursbauer-Plugin …')
    entpacke(laden.KURSBAUER_ZIP, APP + '/moodle/public/local/kikursbauer', laden.KURSBAUER_ORDNER, weg=('.gitignore',))
    print('Koreki-Plugin …')   # der Ordner muss „koreki“ heißen, im Archiv heißt er moodle-local_koreki-<Version>
    entpacke(laden.KOREKI_PLUGIN_ZIP, APP + '/moodle/public/local/koreki', laden.KOREKI_PLUGIN_ORDNER,
             weg=('.gitignore', '.gitattributes'))
    for d in ('apache/bin', 'php', 'mariadb/bin'):
        for dll in VC_DLLS:
            shutil.copy2('C:/Windows/System32/' + dll, f'{APP}/{d}/{dll}')
    shutil.copy2(HIER + '/vorlagen/httpd.conf', APP + '/apache/conf/httpd.conf')
    shutil.copy2(HIER + '/vorlagen/config.php', APP + '/moodle/config.php')
    shutil.copy2(HIER + '/vorlagen/kursbauer_start.php', APP + '/moodle/public/kursbauer_start.php')
    php_ini()
    print(f'Zertifikate: {cacert()} Stammzertifikate')
    werkzeuge()
    aufraeumen()
    print('entpackt:', groesse(APP))


# Für Infobücher als PDF, Arbeitsblätter und Klassenarbeiten (arbeitsblaetter/generator): Python-Pakete und Node
PY_PAKETE = ('PyMuPDF', 'numpy')
# Node aus der Bau-Umgebung (auf GitHub per setup-node); KB_NODE_EXE überschreibt
NODE_EXE = (os.environ.get('KB_NODE_EXE') or shutil.which('node') or 'C:/Program Files/nodejs/node.exe').replace('\\', '/')
SITECUSTOMIZE = '''"""KI-Kursbauer: Das mitgelieferte Python verhält sich wie ein normal installiertes – Skriptordner bzw. aktueller
Ordner stehen vorn in sys.path. Die ._pth-Datei schaltet das sonst ab; sie bleibt, damit fremde Python-Installationen
(Registry, Umgebungsvariablen) nicht hineinfunken."""
import os
import sys

_a = sys.argv[0] if sys.argv else ''
sys.path.insert(0, os.path.dirname(os.path.abspath(_a)) if _a and os.path.isfile(_a) else os.getcwd())
# Ausgaben immer UTF-8: Die Bau-Skripte drucken Emojis (📖 ✏️ …); mit dem Windows-Zeichensatz cp1252 bräche print() ab.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass
'''


def lizenzen():
    """LIZENZ.txt (eigene Teile) und DRITTANBIETER.txt mit den Lizenztexten der fremden Software ins Programm und in den
    Arbeitsordner legen. Versionen werden aus den Dateien gelesen."""
    from importlib import metadata
    lies = lambda p, muster: re.search(muster, open(APP + p, encoding='utf-8').read()).group(1)   # noqa: E731
    werte = {
        '@MOODLE@': lies('/moodle/public/version.php', r"\$release\s*=\s*'([^ ']+)"),
        '@KB@': lies('/moodle/public/local/kikursbauer/version.php', r"release\s*=\s*'([^']+)"),
        '@KOREKI@': lies('/moodle/public/local/koreki/version.php', r"release\s*=\s*'([^']+)"),
        '@TILES@': lies('/moodle/public/course/format/tiles/version.php', r'release\s*=\s*"([^"]+)'),
        '@PYMUPDF@': metadata.version('PyMuPDF'), '@NUMPY@': metadata.version('numpy'),
        '@NODE@': subprocess.run([NODE_EXE, '--version'], capture_output=True, text=True).stdout.strip().lstrip('v'),
    }
    text = open(HIER + '/vorlagen/DRITTANBIETER.txt', encoding='utf-8').read()
    for k, v in werte.items():
        text = re.sub(re.escape(k) + ' *', (v + ' ').ljust(15), text)   # Spalte „Version“ ist 15 Zeichen breit
    assert '@' not in re.sub(r'\S+@\S+', '', text), 'Platzhalter in DRITTANBIETER.txt übrig'
    texte = {'Moodle-GPL-3.txt': '/moodle/COPYING.txt', 'Apache-2.0.txt': '/apache/LICENSE.txt', 'PHP-3.01.txt': '/php/license.txt',
             'MariaDB-GPL-2.txt': '/mariadb/COPYING', 'Python-PSF.txt': '/python/LICENSE.txt',
             'PyMuPDF-AGPL-3.txt': glob.glob(APP + '/python/Lib/site-packages/pymupdf-*.dist-info/COPYING')[0][len(APP):],
             'NumPy-BSD.txt': glob.glob(APP + '/python/Lib/site-packages/numpy-*.dist-info/licenses/LICENSE.txt')[0][len(APP):],
             'docx-MIT.txt': '/arbeitsordner/arbeitsblaetter/generator/node_modules/docx/LICENSE',
             'qrcode-MIT.txt': '/arbeitsordner/arbeitsblaetter/generator/node_modules/qrcode/license'}
    assert werte['@NODE@'] == laden.NODE_VERSION, f"Node {werte['@NODE@']} installiert, laden.py erwartet {laden.NODE_VERSION}"
    os.makedirs(APP + '/lizenzen', exist_ok=True)
    for name, quelle in texte.items():
        shutil.copy2(APP + quelle, APP + '/lizenzen/' + name)
    shutil.copy2(f'{DL}/node-{laden.NODE_VERSION}-LICENSE.txt', APP + '/lizenzen/Node-MIT.txt')
    for ziel in (APP, APP + '/arbeitsordner'):   # UTF-8 mit BOM, damit der Windows-Editor und Inno Setup Umlaute richtig zeigen
        open(ziel + '/DRITTANBIETER.txt', 'w', encoding='utf-8-sig').write(text)
        open(ziel + '/LIZENZ.txt', 'w', encoding='utf-8-sig').write(open(ROOT + '/LIZENZ.txt', encoding='utf-8').read())
    print('Lizenzen:', ', '.join(f'{k.strip("@")} {v}' for k, v in werte.items()))


def werkzeuge():
    """Brücke, Python-Pakete, Node und Arbeitsordner (wiederholbar: python bauen.py werkzeuge)."""
    from importlib import metadata
    for d in ('/bridge', '/setup'):
        if os.path.exists(APP + d):
            shutil.rmtree(APP + d)
    os.makedirs(APP + '/bridge')
    shutil.copy2(PAKET + '/tools/kikursbauer_mcp.py', APP + '/bridge/kikursbauer_mcp.py')
    shutil.copy2(HIER + '/setup/kursbauer_lokal.py', APP + '/bridge/kursbauer_lokal.py')
    shutil.copytree(HIER + '/setup', APP + '/setup', ignore=shutil.ignore_patterns('kursbauer_lokal.py', '__pycache__'))
    py = APP + '/python'
    eingebettet = os.path.basename(glob.glob(py + '/python3*.dll')[-1])
    assert eingebettet == f'python3{sys.version_info.minor}.dll', \
        f'Bau-Python {sys.version_info[:2]} passt nicht zu {eingebettet} – Pakete wären nicht ladbar'
    # ._pth: Brückenordner + site-packages, site einschalten (für sitecustomize)
    pth = glob.glob(py + '/python*._pth')[0]
    zip_ = os.path.basename(glob.glob(py + '/python*.zip')[0])
    open(pth, 'w', encoding='utf-8').write(f'{zip_}\n.\nLib\\site-packages\n..\\bridge\nimport site\n')
    sp = py + '/Lib/site-packages'
    if os.path.exists(sp):
        shutil.rmtree(sp)
    os.makedirs(sp)
    for name in PY_PAKETE:
        d = metadata.distribution(name)
        assert d.version == laden.PYTHON_PAKETE[name], f'{name} {d.version} installiert, laden.py erwartet {laden.PYTHON_PAKETE[name]}'
        n = 0
        for f in d.files:
            if '__pycache__' in f.parts or str(f).startswith('..'):
                continue
            src = d.locate_file(f)
            if os.path.isfile(src):
                ziel = os.path.join(sp, str(f))
                os.makedirs(os.path.dirname(ziel), exist_ok=True)
                shutil.copy2(src, ziel)
                n += 1
        print(f'Python-Paket {name} {d.version}: {n} Dateien')
    open(sp + '/sitecustomize.py', 'w', encoding='utf-8').write(SITECUSTOMIZE)
    # Node (nur node.exe; npm braucht es nicht, node_modules liegen im Arbeitsordner)
    os.makedirs(APP + '/node', exist_ok=True)
    shutil.copy2(NODE_EXE, APP + '/node/node.exe')
    ver = subprocess.run([NODE_EXE, '--version'], capture_output=True, text=True).stdout.strip()
    open(APP + '/node/LIESMICH.txt', 'w', encoding='utf-8').write(
        f'Node.js {ver} (https://nodejs.org), MIT-Lizenz: https://github.com/nodejs/node/blob/main/LICENSE\n')
    print(f'Node {ver}')
    if os.path.exists(APP + '/arbeitsordner'):
        shutil.rmtree(APP + '/arbeitsordner')
    arbeitsordner()
    lizenzen()
    # Bau-Stand: ändert er sich, frischt der Starter beim nächsten Start Claude-Eintrag und Arbeitsordner auf
    open(APP + '/version.txt', 'w', encoding='utf-8').write(time.strftime('%Y%m%d-%H%M%S'))


# Von MariaDB nur behalten, was Starter und Bau brauchen (spart rund 150 MB)
MARIADB_BEHALTEN = {'mariadbd.exe', 'mysqld.exe', 'mariadb.exe', 'mariadb-admin.exe', 'mariadb-install-db.exe', 'mariadb-upgrade.exe',
                    'mariadb-dump.exe', 'mariadb-check.exe'}


def aufraeumen():
    weg = 0
    for f in glob.glob(APP + '/mariadb/bin/*'):
        name = os.path.basename(f).lower()
        if (name.endswith('.exe') and name not in MARIADB_BEHALTEN) or name.endswith(('.lib', '.pdb', '.pl')):
            weg += os.path.getsize(f); os.remove(f)
    for f in glob.glob(APP + '/mariadb/lib/plugin/*'):
        if f.endswith('.lib') or os.path.basename(f) in ('ha_rocksdb.dll', 'ha_connect.dll', 'ha_mroonga.dll',
                                                          'ha_spider.dll', 'ha_s3.dll', 'ha_oqgraph.dll'):
            weg += os.path.getsize(f); os.remove(f)
    print(f'aufgeräumt: {weg/1e6:.0f} MB entfernt')


def arbeitsordner():
    """Vorlage für Dokumente\\KI-Kursbauer: Skills, Werkzeuge, CLAUDE.md für das lokale Moodle."""
    ziel = APP + '/arbeitsordner'
    shutil.copytree(PAKET, ziel, ignore=shutil.ignore_patterns('plugin', 'node_modules', '__pycache__', '*.zip'))
    shutil.copy2(HIER + '/vorlagen/CLAUDE_lokal.md', ziel + '/CLAUDE.md')
    # Eigenes Schullogo und Schulkürzel (installer/lokal/, nicht im Git) statt des Platzhalters
    for name, unter in (('logo.png', 'assets/logo.png'), ('schule.json', 'schule.json')):
        if os.path.exists(f'{LOKAL}/{name}'):
            shutil.copy2(f'{LOKAL}/{name}', f'{ziel}/arbeitsblaetter/generator/{unter}')
            print(f'  eigene Datei: {name}')
    # npm-Pakete des Generators (docx, qrcode) fertig mitliefern – genau die Versionen aus package-lock.json
    npm = os.path.join(os.path.dirname(NODE_EXE), 'npm.cmd')
    subprocess.run([npm, 'ci', '--omit=dev', '--no-audit', '--no-fund'], cwd=ziel + '/arbeitsblaetter/generator', check=True)


def plugin_zip():
    """local_kikursbauer.zip (Ordner kikursbauer/) für Schulen mit eigenem Moodle → _bau/ausgabe/."""
    os.makedirs(HIER + '/_bau/ausgabe', exist_ok=True)
    ziel = HIER + '/_bau/ausgabe/local_kikursbauer.zip'
    with zipfile.ZipFile(f'{DL}/{laden.KURSBAUER_ZIP}') as z, zipfile.ZipFile(ziel, 'w', zipfile.ZIP_DEFLATED) as aus:
        for info in z.infolist():
            rel = info.filename[len(laden.KURSBAUER_ORDNER):]
            if info.filename.startswith(laden.KURSBAUER_ORDNER) and rel and not info.is_dir() and rel != '.gitignore':
                aus.writestr('kikursbauer/' + rel, z.read(info))
    print('Plugin-ZIP:', ziel)


def groesse(pfad):
    s = n = 0
    for wurzel, _, dateien in os.walk(pfad):
        for d in dateien:
            s += os.path.getsize(os.path.join(wurzel, d)); n += 1
    return f'{n} Dateien, {s/1e6:.0f} MB'


def umgebung(daten):
    env = dict(os.environ)
    env.update(KB_APP=APP, KB_DATA=daten, KB_PORT=str(PORT), KB_DBPORT=str(DBPORT))
    return env


def warte_port(port, sek=60):
    ende = time.time() + sek
    while time.time() < ende:
        try:
            socket.create_connection(('127.0.0.1', port), 1).close()
            return True
        except OSError:
            time.sleep(0.5)
    return False


def mariadb_start(daten, logmb=48):
    """Startet MariaDB wie der Starter (48 MB Redo-Log). Beim Bau fährt sie langsam herunter (alles in die Tabellen)."""
    os.makedirs(daten + '/logs', exist_ok=True)
    args = [APP + '/mariadb/bin/mariadbd.exe', '--no-defaults', f'--basedir={APP}/mariadb', f'--datadir={daten}/db',
            f'--port={DBPORT}', '--bind-address=127.0.0.1', '--skip-name-resolve', '--character-set-server=utf8mb4',
            '--collation-server=utf8mb4_unicode_ci', '--innodb-buffer-pool-size=256M', f'--innodb-log-file-size={logmb}M',
            '--max-allowed-packet=64M', '--innodb-fast-shutdown=0', f'--log-error={daten}/logs/mariadb.err', '--skip-log-bin']
    p = subprocess.Popen(args, creationflags=NO_WINDOW)
    if not warte_port(DBPORT):
        raise SystemExit('MariaDB startet nicht – siehe ' + daten + '/logs/mariadb.err')
    return p


def sql(befehl, passwort=BAU_ROOT):
    subprocess.run([APP + '/mariadb/bin/mariadb.exe', '-uroot', f'-p{passwort}', '-h127.0.0.1', f'-P{DBPORT}',
                    '-e', befehl], check=True)


def root_sperren():
    """root wird nach dem Bau nicht mehr gebraucht: sperren, damit kein bekanntes Passwort übrig bleibt.
    Danach gibt es nur noch das Konto „kursbauer“ (Rechte auf die Datenbank moodle + SHUTDOWN), dessen Passwort die
    Ersteinrichtung auf jedem Rechner neu setzt."""
    # mariadb-install-db legt root auch für den Rechnernamen des Bau-Rechners an – der soll nicht mit ausgeliefert
    # werden und lässt sich bei --skip-name-resolve nicht per ALTER USER ändern. Darum direkt in der Rechtetabelle löschen.
    sql("DELETE FROM mysql.global_priv WHERE User='root' AND Host<>'localhost'; DELETE FROM mysql.global_priv WHERE User=''; "
        "FLUSH PRIVILEGES; ALTER USER 'root'@'localhost' ACCOUNT LOCK; FLUSH PRIVILEGES; "
        # Aria lässt gelöschte Zeilen (mit dem Rechnernamen) in der Datei stehen – Tabelle neu schreiben
        "OPTIMIZE TABLE mysql.global_priv;")
    print('root: nur noch localhost, gesperrt')


def php(daten, *args, **kw):
    print('  php', ' '.join(a if len(a) < 60 else a[:57] + '…' for a in args), flush=True)
    return subprocess.run([APP + '/php/php.exe', *args], env=umgebung(daten), check=True, cwd=APP + '/moodle', **kw)


def schritt_vorinstallieren():
    daten = VORLAGE
    if os.path.exists(daten):
        shutil.rmtree(daten)
    os.makedirs(daten + '/moodledata/lang')
    os.makedirs(daten + '/logs')
    print('Datenbank anlegen …')
    subprocess.run([APP + '/mariadb/bin/mariadb-install-db.exe', f'--datadir={daten}/db', f'--password={BAU_ROOT}',
                    f'--port={DBPORT}'], check=True)
    for f in glob.glob(daten + '/db/my.ini'):
        os.remove(f)   # wir übergeben alles auf der Kommandozeile
    p = mariadb_start(daten)
    try:
        sql("CREATE DATABASE moodle DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; "
            f"CREATE USER 'kursbauer'@'127.0.0.1' IDENTIFIED BY '{BAU_DB}'; "
            "GRANT ALL PRIVILEGES ON moodle.* TO 'kursbauer'@'127.0.0.1'; "
            "GRANT SHUTDOWN ON *.* TO 'kursbauer'@'127.0.0.1'; FLUSH PRIVILEGES;")
        entpacke('langpack-de-501.zip', daten + '/moodledata/lang')
        print('Moodle installieren (dauert einige Minuten) …')
        php(daten, 'admin/cli/install_database.php', '--lang=de', '--adminuser=admin', '--adminpass=Kursbauer-Bau-1',
            '--adminemail=admin@example.com', '--supportemail=admin@example.com', '--fullname=KI-Kursbauer Lokal',
            '--shortname=KI-Kursbauer', '--agree-license')
        php(daten, APP + '/setup/bau_nachbereitung.php')
        print('H5P-Inhaltstypen von h5p.org holen …')
        php(daten, 'admin/cli/scheduled_task.php', '--execute=\\core\\task\\h5p_get_content_types_task')
        php(daten, 'admin/cli/purge_caches.php')
        # Spuren des Bau-Rechners (Rechnername) aus Rechte- und Aufgabentabellen entfernen
        sql("DELETE FROM mysql.proxies_priv WHERE Host<>'localhost'; ALTER TABLE mysql.proxies_priv FORCE; "
            "UPDATE moodle.mdl_task_scheduled SET hostname=NULL, pid=NULL; UPDATE moodle.mdl_task_adhoc SET hostname=NULL, pid=NULL; "
            "DELETE FROM moodle.mdl_task_log; OPTIMIZE TABLE moodle.mdl_task_scheduled, moodle.mdl_task_log;")
        root_sperren()
    finally:
        mariadb_stopp(p)
    # Einmal mit anderer Loggröße starten: InnoDB legt eine frische Redo-Logdatei an (alte Inhalte verschwinden);
    # der Starter vergrößert sie beim ersten Start wieder auf 48 MB.
    mariadb_stopp(mariadb_start(daten, logmb=32))
    for muster in ('db/*.err', 'db/aria_log.0*', 'db/*_key.pem', 'db/ddl_recovery-backup.log', 'logs/*'):
        for f in glob.glob(f'{daten}/{muster}'):
            os.remove(f)
    for d in ('cache', 'localcache', 'sessions', 'temp', 'trashdir', 'lock', 'muc'):
        shutil.rmtree(f'{daten}/moodledata/{d}', ignore_errors=True)
    rest = [f for f in glob.glob(daten + '/**/*', recursive=True)
            if os.path.isfile(f) and socket.gethostname().lower().encode() in open(f, 'rb').read().lower()]
    if rest:
        sys.exit(f'ABBRUCH: Rechnername des Bau-Rechners noch in {rest}')
    print('Vorlage:', groesse(daten))


def mariadb_stopp(p):
    subprocess.run([APP + '/mariadb/bin/mariadb-admin.exe', '-ukursbauer', f'-p{BAU_DB}', '-h127.0.0.1',
                    f'-P{DBPORT}', 'shutdown'])
    p.wait(120)


def schritt_starter():
    csc = 'C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    w = lambda pfad: os.path.normpath(pfad)   # csc versteht nur Backslash-Pfade
    subprocess.run([csc, '/nologo', '/target:winexe', '/optimize+', '/codepage:65001',
                    '/out:' + w(APP + '/KI-Kursbauer.exe'), '/win32icon:' + w(HIER + '/starter/kursbauer.ico'),
                    '/r:System.Windows.Forms.dll', '/r:System.Drawing.dll', w(HIER + '/starter/KI-Kursbauer.cs')], check=True)
    print('Starter gebaut:', APP + '/KI-Kursbauer.exe')


def schritt_installer():
    iscc = sorted(glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Programs\Inno Setup 7*\ISCC.exe'))
                  + glob.glob(r'C:\Program Files*\Inno Setup 7*\ISCC.exe'))
    if not iscc:
        raise SystemExit('Inno Setup 7 (ISCC.exe) nicht gefunden.')
    neu = laden.plugin_neuigkeiten() + laden.koreki_plugin_neuigkeiten() + laden.moodle_neuigkeiten()   # Neues da?
    print(chr(10).join(['=' * 70, *neu, '=' * 70]) if neu else f"Kursbauer-Plugin {laden.KURSBAUER['tag']}: aktuell.")
    veraltet, meldung = laden.koreki_check()  # Koreki-Check im Paket aktuell? (wird bei Koreki gepflegt)
    print(chr(10).join(['=' * 70, meldung, '=' * 70]) if veraltet else meldung)
    version = os.environ.get('KB_VERSION', '').lstrip('v')   # auf GitHub aus dem Tag (v0.2.0 → 0.2.0)
    subprocess.run([iscc[0], *([f'/DAppVersion={version}'] if version else []), HIER + '/KI-Kursbauer.iss'], check=True)


if __name__ == '__main__':
    schritte = {'entpacken': schritt_entpacken, 'aufraeumen': aufraeumen, 'vorinstallieren': schritt_vorinstallieren,
                'starter': schritt_starter, 'installer': schritt_installer, 'werkzeuge': werkzeuge,
                'plugin-zip': plugin_zip}
    wahl = sys.argv[1:] or ['alle']
    for w in ([s for s in schritte if s != 'werkzeuge'] if wahl == ['alle'] else wahl):
        print(f'===== {w} =====')
        schritte[w]()
