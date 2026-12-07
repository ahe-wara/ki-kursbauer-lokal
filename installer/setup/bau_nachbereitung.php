<?php
// © 2026 Andreas Heid – Teil des KI-Kursbauers. Lizenz: GNU GPL 3 oder später (wie Moodle), https://www.gnu.org/licenses/gpl-3.0.html
// Nur beim Bauen des Installers: Grundeinstellungen nach der Moodle-Installation.
define('CLI_SCRIPT', true);
require(getenv('KB_APP') . '/moodle/config.php');
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->dirroot . '/course/lib.php');

set_config('enablewebservices', 1);
set_config('webserviceprotocols', 'rest');
set_config('owncategoryonly', 0, 'local_kikursbauer');
set_config('timezone', 'Europe/Berlin');
set_config('country', 'DE');
set_config('enablecompletion', 1);
set_config('format', 'tiles', 'moodlecourse');
set_config('registrationpending', 0);
set_config('lang', 'de');
set_config('langmenu', 0);
set_config('doctonewwindow', 1);

// Kursbereich für die eigenen Kurse
$kat = $DB->get_record('course_categories', ['idnumber' => 'kursbauer']);
if (!$kat) {
    $kat = core_course_category::create(['name' => 'Meine Kurse', 'idnumber' => 'kursbauer',
        'description' => 'Hier legt der KI-Kursbauer die Kurse an.']);
}
// Standard-Kursbereich „Verschiedenes“ bleibt bestehen (Moodle braucht einen).

$dienst = $DB->get_record('external_services', ['shortname' => 'local_kikursbauer'], '*', MUST_EXIST);
$anzahl = $DB->count_records('external_services_functions', ['externalserviceid' => $dienst->id]);
$tiles = $DB->record_exists('external_services_functions', ['externalserviceid' => $dienst->id,
    'functionname' => 'format_tiles_set_image']);
cli_writeln("Kursbereich {$kat->id} „Meine Kurse“, Dienst KI-Kursbauer mit {$anzahl} Funktionen, Kachel-Icons: "
    . ($tiles ? 'ja' : 'NEIN'));

// Koreki-Plugin: Dienst „Koreki“ muss aktiv sein (den Schlüssel erzeugt erst der erste Start beim Nutzer, koreki_zugang.php)
$koreki = $DB->get_record('external_services', ['shortname' => 'local_koreki']);
if (!$koreki || !$koreki->enabled) {
    cli_error('Dienst „Koreki“ (local_koreki) fehlt oder ist nicht aktiv.');
}
$kfunktionen = $DB->count_records('external_services_functions', ['externalserviceid' => $koreki->id]);
$krolle = $DB->record_exists('role', ['shortname' => 'koreki']);
cli_writeln("Dienst Koreki mit {$kfunktionen} Funktionen, Rolle „Koreki“: " . ($krolle ? 'ja' : 'NEIN'));
