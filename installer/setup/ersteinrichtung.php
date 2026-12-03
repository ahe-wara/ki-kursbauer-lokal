<?php
// © 2026 Andreas Heid – Teil des KI-Kursbauers. Lizenz: GNU GPL 3 oder später (wie Moodle), https://www.gnu.org/licenses/gpl-3.0.html
// Erster Start auf dem Rechner der Lehrkraft: neue Passwörter, neuer Token, Caches leeren.
// Schreibt <Datenordner>/zugang.php (Datenbank- und Admin-Passwort) und <Datenordner>/token.txt.
define('CLI_SCRIPT', true);
require(getenv('KB_APP') . '/moodle/config.php');
require_once($CFG->libdir . '/clilib.php');

set_exception_handler(function(Throwable $e) {
    // Fehler mit Ursache ins Protokoll (der Starter leitet die Ausgabe in logs/ersteinrichtung.log).
    fwrite(STDERR, 'FEHLER: ' . $e->getMessage() . (empty($e->debuginfo) ? '' : ' | ' . $e->debuginfo) . PHP_EOL
        . $e->getTraceAsString() . PHP_EOL);
    exit(1);
});

$daten = dirname($CFG->dataroot);
\core\session\manager::set_user(get_admin());
$zufall = function(int $laenge): string {
    $zeichen = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    $s = '';
    for ($i = 0; $i < $laenge; $i++) {
        $s .= $zeichen[random_int(0, strlen($zeichen) - 1)];
    }
    return $s;
};

// 1. Neue Passwörter festlegen (Datenbank-Konto kursbauer, Moodle-Admin). root ist seit dem Bau gesperrt.
$dbpass = $zufall(24);

// 2. Admin-Passwort erneuern (Anmeldung läuft normalerweise über den Startknopf)
$admin = get_admin();
$adminpass = $zufall(12);

$inhalt = "<?php\n// Zugangsdaten des lokalen KI-Kursbauers. Nicht weitergeben.\nreturn " . var_export([
    'dbpass' => $dbpass,
    'adminuser' => $admin->username,
    'adminpass' => $adminpass,
], true) . ";\n";
file_put_contents($daten . '/zugang.php.neu', $inhalt);
// Erst jetzt die Datenbank umstellen – die offene Verbindung bleibt gültig.
// Eigenes Passwort: SET PASSWORD (ALTER USER bräuchte das Recht CREATE USER).
$DB->execute("SET PASSWORD = PASSWORD('$dbpass')");
rename($daten . '/zugang.php.neu', $daten . '/zugang.php');
update_internal_user_password($admin, $adminpass);

// 3. Token für den Dienst KI-Kursbauer neu erzeugen (alte aus dem Bau löschen)
$dienst = $DB->get_record('external_services', ['shortname' => 'local_kikursbauer'], '*', MUST_EXIST);
$DB->delete_records('external_tokens', ['externalserviceid' => $dienst->id]);
$token = \core_external\util::generate_token(EXTERNAL_TOKEN_PERMANENT, $dienst, $admin->id,
    context_system::instance(), 0, '', 'KI-Kursbauer lokal');
file_put_contents($daten . '/token.txt', $token);

purge_all_caches();
cli_writeln('Ersteinrichtung fertig.');
