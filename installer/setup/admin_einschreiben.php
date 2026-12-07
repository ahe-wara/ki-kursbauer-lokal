<?php
// © 2026 Andreas Heid – Teil des KI-Kursbauers. Lizenz: GNU GPL 3 oder später (wie Moodle), https://www.gnu.org/licenses/gpl-3.0.html
// Einmalig nach dem Update: den Admin in allen vorhandenen Kursen als Lehrkraft (Rolle für Kursersteller, manuelle
// Einschreibung) einschreiben. Moodle schreibt Admins nicht ein; Koreki listet aber nur Tests aus „meinen Kursen“.
// Neue Kurse schreibt der Kursbauer ab 1.2.0+ahe.2 selbst ein. Danach <Datenordner>/admin_eingeschrieben.txt als Marke.
define('CLI_SCRIPT', true);
require(getenv('KB_APP') . '/moodle/config.php');
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->libdir . '/enrollib.php');

$marke = dirname($CFG->dataroot) . '/admin_eingeschrieben.txt';
if (is_readable($marke)) {
    cli_writeln('Bereits erledigt.');
    exit(0);
}
$admin = get_admin();
$rolle = !empty($CFG->creatornewroleid) ? (int) $CFG->creatornewroleid
    : (int) $DB->get_field('role', 'id', ['shortname' => 'editingteacher']);
$neu = 0;
$schon = 0;
$ohne = [];
foreach ($DB->get_records_select('course', 'id <> ?', [SITEID], 'id', 'id, shortname') as $kurs) {
    $context = context_course::instance($kurs->id);
    if (is_enrolled($context, $admin->id, '', true)) {
        $schon++;
    } else if (enrol_try_internal_enrol($kurs->id, $admin->id, $rolle)) {
        $neu++;
    } else {
        $ohne[] = $kurs->id;     // keine aktive manuelle Einschreibung im Kurs
    }
}
cli_writeln("Eingeschrieben: $neu, schon eingeschrieben: $schon" .
    ($ohne ? ', ohne manuelle Einschreibung (übersprungen): Kurs ' . implode(', ', $ohne) : '') . '.');
file_put_contents($marke, date('Y-m-d H:i') . " eingeschrieben $neu, vorher $schon\n");
