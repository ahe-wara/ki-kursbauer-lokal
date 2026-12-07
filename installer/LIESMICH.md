# Installer bauen

Baut `KI-Kursbauer-Lokal-Setup-<Version>.exe`: Moodle 5.1 mit Kursbauer-Plugin, Koreki-Plugin und Kursformat Tiles, vorinstalliert, dazu
Apache, PHP, MariaDB, eingebettetes Python (mit PyMuPDF und numpy), Node.js und der Arbeitsordner aus `paket/`.
Nur Windows.

## Voraussetzungen auf dem Bau-Rechner
- Python 3.14 (64 Bit) mit PyMuPDF und numpy in den Versionen aus `PYTHON_PAKETE` in `laden.py` – das eingebettete
  Python im Installer hat dieselbe Version, die Pakete werden aus der eigenen Installation übernommen
- Node.js in der Version `NODE_VERSION` aus `laden.py` (node.exe wird mitgeliefert, npm installiert die Generator-Pakete)
- .NET Framework 4 (für `csc.exe`, ist in Windows enthalten)
- Inno Setup 7 (liegt nach `laden.py` in `_bau/downloads`, einmal installieren)
- Internet beim Laden und beim Vorinstallieren (H5P-Inhaltstypen)

## Ablauf
```
python installer/laden.py                 # Bausteine laden und Prüfsummen prüfen
python installer/bauen.py entpacken       # _bau/app zusammenstellen (ruft auch „werkzeuge“ auf)
python installer/bauen.py vorinstallieren # Moodle einmal installieren → _bau/vorlage (einige Minuten)
python installer/bauen.py starter         # KI-Kursbauer.exe kompilieren
python installer/bauen.py installer       # Setup-Datei → _bau/ausgabe/
python installer/bauen.py plugin-zip      # optional: local_kikursbauer.zip für Schulen mit eigenem Moodle
```
Nach Änderungen an `paket/` oder den Einrichtungsskripten reicht `python installer/bauen.py werkzeuge starter installer`.
`werkzeuge` schreibt eine neue `version.txt`; daran erkennt der Starter nach einer Neuinstallation, dass er den
Arbeitsordner auffrischen soll (Skills, tools, Generator; in der CLAUDE.md nur den Abschnitt „## Umgebung“ – eigene
Notizen bleiben).

**Eigenes Schullogo:** `installer/lokal/logo.png` (und `schule.json` mit Kürzel und Autor) anlegen – der Ordner ist nicht im
Git, `bauen.py` übernimmt die Dateien statt des Platzhalters „Meine Schule“.

Die VC++-Laufzeit-DLLs kommen aus `C:\Windows\System32` des Bau-Rechners (Microsoft erlaubt die app-lokale Weitergabe).
Die Stammzertifikate für PHP werden aus dem Windows-Zertifikatspeicher exportiert, aber nur öffentliche Wurzeln
(AuthRoot und Microsoft); `bauen.py` bricht ab, wenn der Name des Bau-Rechners darin auftaucht.

## Veröffentlichen über GitHub
Der Workflow `.github/workflows/installer.yml` baut auf einem Windows-Rechner von GitHub:
- **Testbau:** auf GitHub unter *Actions › Installer bauen › Run workflow*. Die Setup-Datei liegt danach 7 Tage unter
  „Artifacts“ des Laufs.
- **Neue Version:** Tag setzen und pushen, z. B. `git tag v0.2.0` und `git push origin v0.2.0`. Der Lauf baut, erstellt den
  Herkunftsnachweis und legt ein Release an mit `KI-Kursbauer-Lokal-Setup.exe`, `local_kikursbauer.zip`, `SHA256SUMS.txt` und den
  Quelltext-Archiven von MariaDB und PyMuPDF (GPL-/AGPL-Pflicht). Der Link
  `https://github.com/ahe-wara/ki-kursbauer-lokal/releases/latest/download/KI-Kursbauer-Lokal-Setup.exe` zeigt immer auf die neueste.
- Die Versionsnummer im Setup kommt aus dem Tag (`KB_VERSION`), lokal bleibt sie 0.1.0.
- Vor einem neuen Tag: `python installer/laden.py --plugin` (Kursbauer-Plugin beim Original, Koreki-Plugin, Moodle-Versionen), `python installer/laden.py --koreki`
  (Koreki-Check von hilfe.koreki.org nach `paket/`, Änderung committen) und lokal einmal bauen.

## Kursbauer-Plugin: Quelle und Versionen
- Quelle ist [ahe-wara/moodle-local_kikursbauer](https://github.com/ahe-wara/moodle-local_kikursbauer), festgelegt auf einen
  Tag mit Prüfsumme (`KURSBAUER` in `laden.py`). Das Original liegt bei
  [AndreasFranzSchweizer/moodle-local_kikursbauer](https://github.com/AndreasFranzSchweizer/moodle-local_kikursbauer).
- Vor jeder neuen Setup-Datei meldet `bauen.py installer` (oder `python laden.py --plugin`), ob es im Original neue
  Commits oder Versionen gibt. Dann den Fork abgleichen („Sync fork“), denselben Tag setzen, `KURSBAUER` (tag, commit,
  sha256) nachziehen und neu bauen – oder bewusst beim Stand bleiben.
- Neue Versionsnummern nur, wenn das Original sie vergibt. Eigene Änderungen vorher als Zwischenstand:
  `release = '1.2.0+ahe.1'`, `version` = Nummer des Originals + 1 in den letzten zwei Stellen (2026102202 → 2026102203),
  Tag z. B. `v1.2.0-ahe.1`. Die nächste Version des Originals trägt ein späteres Datum und liegt sicher darüber.
- Änderungen am Plugin im Fork auf einem eigenen Branch und als Pull Request ans Original.

## Moodle-Version
- Festgelegt auf eine genaue Version mit Prüfsumme (`MOODLE` in `laden.py`, z. B. 5.1.10 aus `packaging.moodle.org/stable501`).
  So baut jeder Lauf dasselbe Moodle, unabhängig vom Tag des Baus.
- Vor jedem Release meldet `python installer/laden.py --plugin` (und `bauen.py installer`) neuere Versionen im selben Zweig
  (Fehler- und Sicherheitskorrekturen, zeitnah nachziehen) und neue Hauptversionen.
- **Nie zurückstufen:** Die neue Version muss mindestens so neu sein wie die zuletzt ausgelieferte, sonst startet Moodle bei
  den Lehrkräften nach dem Update nicht mehr.
- **Neue Hauptversion** (z. B. 5.1 → 5.3) nur als eigenes Release: Gibt es Tiles, Kursbauer- und Koreki-Plugin für die
  Version? Passt die PHP-Version? Sprachpaket (`langpack-de-<zweig>`) mitziehen. Update-Test mit echten Kursdaten, im
  Release-Text „großes Update“. Die Lehrkraft entscheidet das nicht selbst – mit neuem Programm und alter Datenbank liefe
  Moodle nicht.

## Koreki-Plugin
- [koreki-org/moodle-local_koreki](https://github.com/koreki-org/moodle-local_koreki), festgelegt auf einen Tag mit Prüfsumme
  (`KOREKI_PLUGIN` in `laden.py`). Im Archiv heißt der Ordner `moodle-local_koreki-<Version>`, `bauen.py` entpackt ihn nach
  `moodle/public/local/koreki`. Das Plugin legt Dienst und Rolle „Koreki“ selbst an; `bau_nachbereitung.php` prüft das.
- Schlüssel: Im Bau entsteht keiner. Beim ersten Start beim Nutzer (und beim ersten Start nach dem Update von einer Version
  ohne Koreki-Plugin) erzeugt `setup/koreki_zugang.php` einen eigenen Token für den Dienst „Koreki“ und legt ihn in
  `<Datenordner>/koreki_token.txt` ab. Im Startfenster zeigt „Mit Koreki verbinden“ Adresse und Schlüssel und kopiert ihn.
  In Koreki: *Einstellungen › Moodle verbinden*.
- Koreki listet nur Tests aus Kursen, in denen man eingeschrieben ist; Moodle schreibt Admins nicht ein. Deshalb schreibt
  der Kursbauer (ab 1.2.0+ahe.2) den Ersteller jedes neuen Kurses als Lehrkraft ein, auch den Admin. Für Kurse aus der
  Zeit davor schreibt `setup/admin_einschreiben.php` den Admin einmalig in alle vorhandenen Kurse ein (Marke
  `<Datenordner>/admin_eingeschrieben.txt`, Protokoll `logs/admin_einschreiben.log`).

## Update über eine ältere Version
Die Datenbank liegt im Datenordner und wird nur beim ersten Start aus der Vorlage kopiert. Ändert sich der Bau-Stand
(`version.txt`), kopiert der Starter zuerst – noch vor dem Start der Datenbank – den Ordner `db` nach
`<Datenordner>/sicherung_vor_update` (immer nur eine Sicherung, mit `LIESMICH.txt` zum Zurückholen). Dann führt er
`admin/cli/upgrade.php --non-interactive` aus (Protokoll `logs/aktualisierung.log`) und frischt danach Claude-Eintrag und
Arbeitsordner auf. Schlägt die Aktualisierung fehl, startet Moodle nicht, und beim nächsten Start wird es erneut versucht;
die Sicherung für diesen Stand wird dabei nicht mit der halb aktualisierten Datenbank überschrieben. Ohne Sicherung (z. B.
Laufwerk voll) wird nicht aktualisiert.

## Testen auf dem Bau-Rechner
Ohne die eigenen Ordner zu berühren: Umgebungsvariablen `KB_TEST_DATEN`, `KB_TEST_DOKUMENTE` (Starter) und `KB_TEST_HOME`
(Eintrag in Claude) auf Testordner setzen und `_bau/app/KI-Kursbauer.exe` starten. Dafür braucht der Starter die Vorlage
unter `_bau/app/vorlage` – eine Verknüpfung dorthin **vor** `bauen.py installer` wieder entfernen.
Ablauf für Testpersonen: [Testanleitung.md](Testanleitung.md).

## Vor der Weitergabe prüfen
Programm, Vorlage und Arbeitsordner nach Namen, Mail-Adressen, Rechnernamen, Benutzerpfaden und internen Links
durchsuchen (z. B. `grep -rIl` über `_bau/app` und `_bau/vorlage` ohne `moodledata`), Word-/PDF-Metadaten ansehen.
Fremde Mail-Adressen in Moodle-Quelltexten (Autoren) sind in Ordnung.

## Offene Punkte
- Nicht digital signiert (SmartScreen-Warnung).
- Benutzernamen mit Umlauten im Pfad noch nicht getestet.
- Knopf „Kurs für die Schule sichern“ (.mbz) fehlt noch.
- Moodle 5.1 statt 5.3, weil es das Kursformat Tiles für 5.3 noch nicht gibt.
