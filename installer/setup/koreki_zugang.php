<?php
// © 2026 Andreas Heid – Teil des KI-Kursbauers. Lizenz: GNU GPL 3 oder später (wie Moodle), https://www.gnu.org/licenses/gpl-3.0.html
// Schlüssel für Koreki: beim ersten Start (und beim ersten Start nach dem Update auf eine Version mit Koreki-Plugin)
// einen eigenen Token für den Dienst „Koreki“ (local_koreki) erzeugen und nach <Datenordner>/koreki_token.txt schreiben.
// Jede Installation bekommt ihren eigenen Schlüssel; Tokens aus dem Bau werden gelöscht. Der Token wird nie ausgegeben.
define('CLI_SCRIPT', true);
require(getenv('KB_APP') . '/moodle/config.php');
require_once($CFG->libdir . '/clilib.php');

$daten = dirname($CFG->dataroot);
$datei = $daten . '/koreki_token.txt';
if (is_readable($datei) && trim(file_get_contents($datei)) !== '') {
    cli_writeln('Koreki-Schlüssel vorhanden.');
    exit(0);
}
$dienst = $DB->get_record('external_services', ['shortname' => 'local_koreki']);
if (!$dienst) {
    cli_writeln('Koreki-Plugin nicht installiert – kein Schlüssel.');
    exit(0);
}
\core\session\manager::set_user(get_admin());
$DB->delete_records('external_tokens', ['externalserviceid' => $dienst->id]);
$token = \core_external\util::generate_token(EXTERNAL_TOKEN_PERMANENT, $dienst, get_admin()->id,
    context_system::instance(), 0, '', 'Koreki (KI-Kursbauer lokal)');
file_put_contents($datei . '.neu', $token);
rename($datei . '.neu', $datei);
cli_writeln('Koreki-Schlüssel erzeugt.');
