<?php  // Moodle-Konfiguration des KI-Kursbauers (lokal). Pfade und Passwort kommen aus dem Datenordner.
// © 2026 Andreas Heid – Teil des KI-Kursbauers. Lizenz: GNU GPL 3 oder später (wie Moodle), https://www.gnu.org/licenses/gpl-3.0.html
unset($CFG);
global $CFG;
$CFG = new stdClass();

$kbdaten = getenv('KB_DATA');
if (!$kbdaten) {
    $kbdaten = getenv('LOCALAPPDATA') . '/KI-Kursbauer/daten';
}
$kbdaten = rtrim(str_replace('\\', '/', $kbdaten), '/');
$kbzugang = is_readable($kbdaten . '/zugang.php') ? include($kbdaten . '/zugang.php') : [];
$kbport = getenv('KB_PORT') ?: '8642';

$CFG->dbtype    = 'mariadb';
$CFG->dblibrary = 'native';
$CFG->dbhost    = '127.0.0.1';
$CFG->dbname    = 'moodle';
$CFG->dbuser    = 'kursbauer';
$CFG->dbpass    = $kbzugang['dbpass'] ?? 'kursbauer-bau';
$CFG->prefix    = 'mdl_';
$CFG->dboptions = [
    'dbpersist' => 0,
    'dbport' => (int) (getenv('KB_DBPORT') ?: 3342),
    'dbsocket' => '',
    'dbcollation' => 'utf8mb4_unicode_ci',
];

$CFG->wwwroot   = 'http://127.0.0.1:' . $kbport;
$CFG->dataroot  = $kbdaten . '/moodledata';
$CFG->admin     = 'admin';
$CFG->directorypermissions = 0777;
$CFG->routerconfigured = true;

// Nur lokal: keine Registrierungs- und Update-Hinweise
$CFG->site_is_public = false;
$CFG->disableupdatenotifications = true;
$CFG->disableupdateautodeploy = true;
$CFG->preventexecpath = true;

require_once(__DIR__ . '/lib/setup.php');
