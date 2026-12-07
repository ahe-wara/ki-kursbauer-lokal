// Klassenarbeiten (Kopf BFK · Datum/Name/Klasse, Kasten mit Zeit/Punkten,
// Aufgaben ohne Antwortfelder hintereinander – wegen KI-Korrektur; Karo-Seiten als eigene Datei zum Stapelscannen).
// Aufruf: node build_ka.js KURS/KA1  → „<Titel>.docx“ (Aufgaben), „<Titel> - Antwortbogen.docx“ (Karo-Seiten), „<Titel> - Lösung.docx“
const fs = require('fs');
const path = require('path');
const { Packer } = require('docx');
const L = require('./layout');

const unit = process.argv[2];
const DIR = path.join(__dirname, '..', unit);
const K = require(path.join(DIR, 'ka.js'));
// Antwortbogen-Seiten (bis 45 min 4 · bis 60 min 5 · bis 90 min 6 · länger 7); `karoseiten` in ka.js geht vor
const KAROSEITEN = K.karoseiten || (K.zeit <= 45 ? 4 : K.zeit <= 60 ? 5 : K.zeit <= 90 ? 6 : 7);
const ZEILEN = K.karozeilen || 45;     // Karo-Zeilen je Seite (A4 abzüglich Kopf, Fuß und Überschrift); bis kurz über den Fuß

const abs = (p) => path.resolve(DIR, p);
// ki: false – in Klassenarbeiten steht kein KI-Hinweis im Fuß
const KOPF = { fach: 'BFK', felder: ['Datum:', 'Name:', 'Klasse:'], ki: false, rand: { bottom: 1000 } };

function block(b, loesung, nr) {        // nr: laufender Buchstabe – Teilaufgaben zählen über mehrere Blöcke einer Aufgabe weiter
  const out = [];
  if (b.t) out.push(L.para(L.rich(b.t), { spacing: { after: 100, line: 336 }, keepNext: true }));   // Einleitung bleibt bei den Teilaufgaben
  // Teilaufgabe: 'Text' oder ['Text', Punkte] – die Punkte stehen am Ende der Frage.
  // keepNext bis zur vorletzten Teilaufgabe: eine Aufgabe bleibt mit Angaben, Bild und Tabelle auf einer Seite
  (b.items || []).forEach((it) => {
    nr.i += 1;
    const [txt, p] = Array.isArray(it) ? it : [it, null];
    out.push(L.para(L.rich(`${String.fromCharCode(96 + nr.i)})  ${txt}${p ? ` **(${p} P)**` : ''}`),
      { spacing: { after: 140, line: 300 }, indent: { left: 360, hanging: 260 }, keepNext: nr.i < nr.gesamt, keepLines: true }));
  });
  // Code/Mitschnitt: jede Zeile ein eigener Absatz, sonst gehen die Zeilenumbrüche verloren
  if (b.pre) b.pre.split(String.fromCharCode(10)).forEach((z, i, arr) => out.push(L.para(L.rich([[z || ' ', { code: true, b: true }]]),
    { spacing: { before: i === 0 ? 160 : 0, after: i === arr.length - 1 ? 260 : 40, line: 280 }, keepNext: true })));
  if (b.tabelle) out.push(L.para(L.run(''), { spacing: { after: 160 }, keepNext: true }));   // Abstand hält die Tabelle bei der Aufgabe
  if (b.tabelle) out.push(L.dataTable(b.tabelle.kopf, b.tabelle.zeilen, b.tabelle.breiten
    ? b.tabelle.breiten.map((x) => Math.floor(L.W * x / b.tabelle.breiten.reduce((a, c) => a + c, 0)))
    : undefined, b.tabelle.hoehe));
  if (b.tabelle) out.push(L.para(L.run(''), { spacing: { before: 0, after: 220 }, keepNext: true }));   // kein spacer: der würde die Kette der Aufgabe unterbrechen
  if (b.bild) out.push(...L.image(abs(b.bild), b.bildbreite || 430, b.bildunterschrift, true));
  if (loesung && b.loesung) out.push(L.solution(b.loesung));
  return out;
}

function doc(loesung) {
  const kinder = [...L.pruefungskopf(K.nr, K.thema + (loesung ? ' – Lösung' : ''), K.zeit,
    K.aufgaben.reduce((s, a) => s + a.punkte, 0), K.hinweise)];
  // Übergeordnetes Szenario (optional): kurz vor Aufgabe 1; alles, was eine Aufgabe zum Lösen braucht, steht trotzdem in der Aufgabe selbst
  if (K.szenario) {
    [].concat(K.szenario).forEach((s, i) => kinder.push(L.para(L.rich((i === 0 ? '**Ausgangssituation:** ' : '') + s), { spacing: { before: 0, after: 100, line: 300 } })));
    kinder.push(L.spacer(80));
  }
  K.aufgaben.forEach((a, i) => {
    if (a.neueSeite) kinder.push(L.seitenumbruch());   // Aufgabe soll auf einer neuen Seite beginnen
    kinder.push(L.pruefungsaufgabe(i + 1, a.thema, a.punkte));
    const nr = { i: 0, gesamt: a.bloecke.reduce((n, b) => n + (b.items ? b.items.length : 0), 0) };
    // Punkte der Teilaufgaben müssen die Aufgabenpunktzahl ergeben (sonst stimmt die Bewertung nicht)
    const teil = a.bloecke.flatMap((b) => b.items || []).filter(Array.isArray).reduce((n, [, p]) => n + p, 0);
    if (teil && teil !== a.punkte) throw new Error(`Aufgabe ${i + 1} (${a.thema}): Teilpunkte ${teil} ≠ ${a.punkte}`);
    a.bloecke.forEach((b) => kinder.push(...block(b, loesung, nr)));
    kinder.push(L.spacer(120));
  });
  return L.makeDoc([kinder], {}, KOPF);
}

// Antwortbogen als eigene Datei: die beschriebenen Bögen lassen sich als Stapel scannen (z. B. für eine KI-gestützte Korrektur).
// Kein Titelblock – Datum/Name/Klasse steht im Seitenkopf jeder Seite, damit jede gescannte Seite zuzuordnen ist.
function antwortbogen() {
  const kinder = [];
  for (let s = 0; s < KAROSEITEN; s++) {
    // Seitenzahl „Seite x von y“ steht im Fuß. Umbruch an der Überschrift selbst (ein leerer Umbruch-Absatz kostet eine Zeile)
    kinder.push(L.para(L.rich(`**Antwortbogen – ${K.nr}** · Aufgabennummer immer davorschreiben, z. B. „1 b)“`),
      { spacing: { before: 0, after: 80 }, pageBreakBefore: s > 0 }));
    kinder.push(L.grid(ZEILEN));
  }
  // Word braucht nach einer Tabelle am Dokumentende einen Absatz – winzig halten, sonst entsteht eine leere fünfte Seite
  kinder.push(L.para(L.run('', { size: 2 }), { spacing: { before: 0, after: 0, line: 40, lineRule: 'exact' } }));
  return L.makeDoc([kinder], {}, KOPF);
}

(async () => {
  for (const [datei, d] of [[K.datei, doc(false)], [`${K.datei} - Antwortbogen`, antwortbogen()], [`${K.datei} - Lösung`, doc(true)]]) {
    const f = path.join(DIR, `${datei}.docx`);
    fs.writeFileSync(f, await Packer.toBuffer(d));
    console.log('geschrieben:', path.basename(f));
  }
})();
