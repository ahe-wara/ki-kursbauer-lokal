<?php
// © 2026 Andreas Heid – Teil des KI-Kursbauers. Lizenz: GNU GPL 3 oder später (wie Moodle), https://www.gnu.org/licenses/gpl-3.0.html
// Anmeldung per Startknopf des KI-Kursbauers: nur von diesem Rechner und nur mit dem Einmal-Schlüssel,
// den der Starter in den Datenordner schreibt.
require(__DIR__ . '/../config.php');

$ziel = new moodle_url('/my/courses.php');
$ip = getremoteaddr();
if (!in_array($ip, ['127.0.0.1', '::1'], true)) {
    throw new moodle_exception('accessdenied', 'admin');
}
$schluessel = optional_param('k', '', PARAM_ALPHANUM);
$datei = dirname($CFG->dataroot) . '/start.key';
$soll = is_readable($datei) ? trim((string) file_get_contents($datei)) : '';
@unlink($datei);
if ($soll === '' || $schluessel === '' || !hash_equals($soll, $schluessel)) {
    redirect(isloggedin() && !isguestuser() ? $ziel : new moodle_url('/login/index.php'));
}
if (!isloggedin() || isguestuser()) {
    complete_user_login(get_admin());
}
redirect($ziel);
