// Erzeugt die Muster-Vorlagen (Arbeitsblatt mit Lösungsbeispiel, Infoblatt) zur Abstimmung des Layouts.
const fs = require('fs');
const path = require('path');
const QRCode = require('qrcode');
const { Packer } = require('docx');
const L = require('./layout');

const OUT = path.join(__dirname, '..', 'vorlage');
fs.mkdirSync(OUT, { recursive: true });

(async () => {
  // ---------------------------------------------------------------- Arbeitsblatt
  const seite1 = [
    L.kicker('Arbeitsblatt'),
    L.title('{{Titel der Lerneinheit}}', 90, [1]),
    L.h2('Einleitung'),
    L.sideBySide(
      [L.text('{{Situation aus dem Kundenauftrag, 2–4 Sätze. Beispiel: Die Nordwind Medizintechnik GmbH entwickelt eine Transportbox für Impfstoffe, die von einem Microcontroller gesteuert wird …}}'),
        L.text([L.run('Ihr Auftrag: ', { bold: true }), L.run('{{Was die Schülerinnen und Schüler in dieser Einheit klären sollen.}}')])],
      L.image(null, 150, '{{Bild zur Situation}}')),
    L.h2('Erarbeitung'),
    L.box('Material:', 'Bearbeiten Sie die Aufgaben mit Hilfe des Infoblatts „{{Thema}}“.'),
    L.h3('{{Unterthema 1}}'),
    ...L.task('A1', '{{Aufgabentext, z. B. Erläutern Sie mit Hilfe des Infoblatts den Begriff …}}', 10),
    L.grid(6),
    ...L.task('A2', ['{{Aufgabe mit Tabelle: Ergänzen Sie die Tabelle.}}'], 10),
    L.dataTable(['{{Größe}}', '{{Formelzeichen}}', '{{Einheit}}'], [['{{Spannung}}', '', ''], ['{{Ladung}}', '', ''], ['{{Stromstärke}}', '', '']], [4070, 2500, 2500]),
    L.h3('{{Unterthema 2}}'),
    ...L.task('A3', ['{{Rechenaufgabe mit Teilaufgaben:}}', 'a) {{…}}', 'b) {{…}}'], 15),
    L.grid(9, 'Antwort'),
  ];
  const uebung = [
    L.kicker('Übung'),
    L.title('{{Titel der Lerneinheit}}', 15, [1]),
    L.text('Prüfen Sie Ihr Wissen. Die Aufgaben entsprechen dem Selbsttest in Moodle.'),
    ...L.task('Ü1', '{{Multiple-Choice-Frage aus dem Selbsttest}} Kreuzen Sie die richtige Antwort an.', 3),
    ...L.choices(['{{Antwort 1}}', '{{Antwort 2}}', '{{Antwort 3}}', '{{Antwort 4}}']),
    ...L.task('Ü2', '{{Zuordnungsfrage}} Ordnen Sie zu, indem Sie den passenden Buchstaben eintragen.', 5),
    L.dataTable(['{{Begriff}}', 'Buchstabe', '{{Bedeutung}}'], [['{{Begriff 1}}', '', 'A  {{Bedeutung A}}'], ['{{Begriff 2}}', '', 'B  {{Bedeutung B}}'], ['{{Begriff 3}}', '', 'C  {{Bedeutung C}}']], [3000, 1400, 4670]),
    ...L.task('Ü3', '{{Rechenfrage aus dem Selbsttest mit anderen Zahlen}} Notieren Sie den Rechenweg.', 5),
    L.grid(5, 'Rechenweg'),
  ];
  const abLoesung = [
    L.kicker('Arbeitsblatt – Lösung'),
    L.title('{{Titel der Lerneinheit}}', 90, [1]),
    L.h2('Erarbeitung'),
    ...L.task('A1', '{{Aufgabentext}}', 10),
    L.solution(['{{Musterlösung aus Moodle in roter Schrift, z. B. Die elektrische Spannung ist das Ausgleichsbestreben getrennter Ladungen …}}']),
    ...L.task('A3', ['{{Rechenaufgabe}}'], 15),
    L.solution(['a)  W = F · s = 6 mN · 0,06 m = 0,36 mJ', 'b)  U = W / Q = 0,36 mJ / 0,03 mC = 12 V']),
  ];
  const uebLoesung = [
    L.kicker('Übung – Lösung'),
    L.title('{{Titel der Lerneinheit}}', 15, [1]),
    ...L.task('Ü1', '{{Multiple-Choice-Frage}}', 3),
    L.solution('b)  {{richtige Antwort}}'),
    ...L.task('Ü2', '{{Zuordnungsfrage}}', 5),
    L.solution(['{{Begriff 1}} → B  ·  {{Begriff 2}} → A  ·  {{Begriff 3}} → C']),
    ...L.task('Ü3', '{{Rechenfrage}}', 5),
    L.solution(['{{Rechenweg mit Ergebnis}}']),
  ];
  const quelle = { 1: '{{Quelle, z. B. Elektrotechnik-Elektronik Grundwissen, Verlag Europa-Lehrmittel, 17. Aufl. 2020, S. 13–14}}' };
  const files = {
    'Vorlage - Arbeitsblatt.docx': seite1, 'Vorlage - Arbeitsblatt - Lösung.docx': abLoesung,
    'Vorlage - Übung.docx': uebung, 'Vorlage - Übung - Lösung.docx': uebLoesung,
  };
  for (const [name, children] of Object.entries(files)) {
    fs.writeFileSync(path.join(OUT, name), await Packer.toBuffer(L.makeDoc([children], quelle)));
  }

  // ---------------------------------------------------------------- Infoblatt
  const qr = await QRCode.toBuffer('https://phet.colorado.edu/de/', { width: 300, margin: 1 });
  const info = [
    L.kicker('Infoblatt'),
    L.title('{{Thema}}', 20, [1]),
    L.text('{{Kurze Einleitung: Worum geht es auf diesem Infoblatt?}}'),
    L.h2('1  {{Überschrift}}'),
    L.text('{{Fließtext aus der Info-Seite in Moodle. Absätze bleiben kurz, Fachbegriffe werden fett hervorgehoben.}}'),
    ...L.bullets(['{{Aufzählungspunkt 1}}', '{{Aufzählungspunkt 2}}']),
    L.dataTable(['{{Spalte 1}}', '{{Spalte 2}}', '{{Spalte 3}}'], [['{{…}}', '{{…}}', '{{…}}'], ['{{…}}', '{{…}}', '{{…}}']]),
    L.spacer(160),
    L.box('Merke:', '{{Merksatz aus der Info-Seite}}'),
    L.h2('2  {{Überschrift}}'),
    L.text('{{Fließtext mit Formel:}}'),
    L.para(L.run('{{U = W / Q}}', { size: 28, bold: true }), { alignment: 'center', spacing: { before: 120, after: 160 } }),
    ...L.image(null, 260, 'Abb. 1: {{Bildbeschreibung}} (Quelle: {{…}})'),
    L.h2('Weiterführende Informationen'),
    L.text('Reichen die Informationen nicht aus, finden Sie hier weitere Erklärungen:'),
    L.qrRow(qr, '{{Titel des Links, z. B. PhET-Simulation „Ballons und statische Elektrizität“}}', '{{https://…}}'),
  ];
  const ib = L.makeDoc([info], { 1: '{{Quellen des Infoblatts}}' });
  fs.writeFileSync(path.join(OUT, 'Vorlage - Infoblatt.docx'), await Packer.toBuffer(ib));
  console.log('Vorlagen geschrieben:', OUT);
})();
