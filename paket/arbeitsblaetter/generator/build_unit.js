// Erzeugt aus quelle.json (+ anpassung.json) die fünf Dateien einer Einheit:
// Infoblatt, Arbeitsblatt, Arbeitsblatt – Lösung, Übung, Übung – Lösung.
// Aufruf: node build_unit.js C1
const fs = require('fs');
const path = require('path');
const QRCode = require('qrcode');
const { Packer, AlignmentType } = require('docx');
const L = require('./layout');

const unit = process.argv[2];
const DIR = path.join(__dirname, '..', unit);
const Q = JSON.parse(fs.readFileSync(path.join(DIR, 'quelle.json'), 'utf8'));
const A = fs.existsSync(path.join(DIR, 'anpassung.json')) ? JSON.parse(fs.readFileSync(path.join(DIR, 'anpassung.json'), 'utf8')) : {};
const abs = (p) => path.resolve(DIR, p);
const dec = (s) => String(s).replace(/(\d)\.(\d)/g, '$1,$2');
// GIFT-Feedback ist ohne = und : geschrieben – für Papier in Formelschreibweise zurückwandeln
// „X ist …“ nur dann zu „X = …“, wenn eine Rechnung folgt (nicht bei „Bei konstantem R ist I proportional zu U“)
const math = (s) => dec(s).replace(/(^|[\s(])([A-Za-zÜü]{1,3}) ist (?=[\d(]|[A-Za-z]{1,3} (?:mal|geteilt|\/|·|-|\+|−))/g, '$1$2 = ').replace(/ mal /g, ' · ')
  .replace(/ geteilt durch /g, ' / ').replace(/, also /g, ': ').replace(/ ergibt /g, ' = ');
const PREFIX = `${path.basename(unit)} ${Q.titel}`;

// ---------------------------------------------------------------- Infoblatt
function infoElements(blocks, footnotes) {
  const out = [];
  let abb = 0;
  for (const b of blocks) {
    if (b.type === 'h3') out.push(L.h2(b.text.replace(/^(\d+)\s+/, '$1  ')));
    else if (b.type === 'p') L.lines(b.runs).forEach((l) => out.push(L.text(l)));
    else if (b.type === 'formula') out.push(L.para(L.rich(b.runs, { size: 26, bold: true }), { alignment: AlignmentType.CENTER, spacing: { before: 120, after: 160 } }));
    else if (b.type === 'box') { out.push(L.spacer(60)); out.push(L.box(null, [b.runs])); out.push(L.spacer(60)); }
    else if (b.type === 'list') b.items.forEach((it) => out.push(L.para([L.run('•  '), ...L.rich(it)], { indent: { left: 360, hanging: 220 }, spacing: { after: 60 } })));
    else if (b.type === 'table') { out.push(tableOf(b.rows)); out.push(L.spacer(120)); }
    else if (b.type === 'figure') out.push(...figureOf(b));
    else if (b.type === 'image') {
      const img = (A.info?.bilder || []).find((x) => b.text.includes(x.platzhalter));
      if (img) { abb += 1; out.push(...L.image(abs(img.datei), img.breite || 300, img.unterschrift)); if (img.quelle) footnotes.push(img.quelle); }
    }
  }
  return out;
}
// Bilder aus Moodle (von export_unit.py heruntergeladen); anpassung.json kann Bilder weglassen (bilder_weglassen: [Dateiname])
function figureOf(b) {
  const skip = A.bilder_weglassen || [];
  const imgs = b.images.filter((i) => !skip.some((s) => i.datei.endsWith(s))).map((i) => ({ file: abs(i.datei), width: i.breite }));
  return imgs.length ? L.figure(imgs, b.caption) : [];
}
function tableOf(rows) {
  const head = rows[0].map((c) => c.runs);
  const body = rows.slice(1).map((r) => r.map((c) => c.runs));
  const n = head.length;
  return L.dataTable(head, body, Array(n).fill(Math.floor(L.W / n)));
}

// ---------------------------------------------------------------- Aufgaben
const EXTRA = fs.existsSync(path.join(DIR, 'raster_extra.json')) ? JSON.parse(fs.readFileSync(path.join(DIR, 'raster_extra.json'), 'utf8')) : {};
let docName = '';
const extra = (id) => (EXTRA[docName] || {})[id] || 0;
// Grundwert nach erwarteter Antwortlänge: je Teilaufgabe 2 Zeilen, bei Rechnungen 3 Zeilen
// Grundwert nach erwarteter Antwortlänge: je Teilaufgabe 2,5 Karozeilen, bei Rechnungen 4 (eine Karozeile = 5 mm).
function rowsFor(t) {
  if (A.rasterzeilen?.[t.nr]) return A.rasterzeilen[t.nr];
  const txt = JSON.stringify(taskContent(t));
  const parts = Math.max(1, (txt.match(/[a-d]\)/g) || []).length);
  const calc = /[Bb]erechnen|Rechnung|Rechenweg/.test(txt);
  return Math.max(4, Math.ceil(parts * (calc ? 4 : 2.5)) + 1);
}
// Absätze und Aufzählungen als Zeilen (nummerierte Listen als a), b), c) wie in den Moodle-Seiten)
const plain = (runs) => runs.map((r) => r[0]).join('');
// Zeilen, die auf Papier nicht gebraucht werden (Selbsttest-Hinweis, Quellenzeile steht als Fußnote)
const WEG = /Zum Schluss: Machen Sie den Selbsttest|^\s*Fachliche Grundlage:/;
// ersetzen (anpassung.json): [[alt, neu], …] – enthält eine Zeile „alt“, wird sie als Text mit „neu“ statt „alt“ ausgegeben; neu = "" löscht die Zeile
function ersetze(runs) {
  const t = plain(runs);
  const r = (A.ersetzen || []).find(([alt]) => t.includes(alt));
  if (!r) return runs;
  const neu = t.replace(r[0], r[1]).trim();
  return neu ? [[neu, {}]] : null;
}
function paraLines(blocks) {
  const out0 = [];
  paraLines0(blocks, out0);
  return out0.map(ersetze).filter((x) => x && x.length && !WEG.test(plain(x)));
}
function paraLines0(blocks, out) {
  let nr = 0;   // Aufzählungen einer Aufgabe durchgehend a), b), c) … (auch bei mehreren <ol> nacheinander)
  const luecke = (runs) => runs.map(([t, f]) => [t.replace(/_{3,}/g, '________________'), f]);   // Lücken breit genug zum Schreiben
  blocks.forEach((b) => {
    if (b.type === 'p') out.push(luecke(b.runs));
    // Tipp-/Achtung-Kästen aus Moodle als eigene Zeile
    else if (b.type === 'box') out.push(b.runs);
    else if (b.type === 'list') b.items.forEach((it) => out.push([[b.ordered ? `${String.fromCharCode(97 + nr++)})  ` : '•  ', {}], ...luecke(it)]));
    // Code (<pre>): einzeilig (Telegramm) fett und eingerückt; mehrzeilig (Programm) klein, damit lange Zeilen nicht umbrechen
    else if (b.type === 'pre') {
      const z = b.text.split(/\r?\n/);
      z.forEach((l) => out.push(z.length > 1 ? [['   ' + l, { code: true, klein: true }]] : [['      ' + l, { code: true, b: true }]]));
    }
  });
}
function taskContent(t) {
  const o = A.aufgaben?.[t.nr];
  if (o?.text) return o.text;
  return paraLines(t.blocks);
}
function taskElements(t, withGrid = true) {
  if (A.aufgaben?.[t.nr]?.weg) return [];        // "weg": true – Aufgabe nur in Moodle, nicht auf Papier (Seitenbudget)
  const out = [...L.task(t.nr, taskContent(t), t.minutes, A.aufgaben?.[t.nr]?.titel || t.title)];
  const o = A.aufgaben?.[t.nr];
  // ohne_tabelle: Ausfülltabelle aus Moodle weglassen (Zeilen zu niedrig zum Schreiben) – Zuordnung dann als Liste im Text
  // tabelle: eigene (Ausfüll-)Tabelle aus anpassung.json {kopf, zeilen, breiten (Anteile), hoehe (twip)} statt der Moodle-Tabelle
  if (o?.tabelle) {
    const tb = o.tabelle, n = tb.kopf.length, anteile = tb.breiten || Array(n).fill(1), summe = anteile.reduce((a, b) => a + b, 0);
    out.push(L.dataTable(tb.kopf, tb.zeilen, anteile.map((x) => Math.floor(L.W * x / summe)), tb.hoehe)); out.push(L.spacer(80));
  } else if (!o?.ohne_tabelle) t.blocks.filter((b) => b.type === 'table').forEach((b) => { out.push(tableOf(b.rows)); out.push(L.spacer(80)); });
  if (o?.bild) out.push(...L.image(abs(o.bild), o.bildbreite || 360));   // Abbildung bleibt bei ihrer Aufgabe; das Karofeld danach darf umbrechen
  else t.blocks.filter((b) => b.type === 'figure').forEach((b) => out.push(...figureOf(b)));
  if (withGrid && !(o?.rasterzeilen === 0 || A.rasterzeilen?.[t.nr] === 0)) out.push(L.grid(rowsFor(t) + extra(t.nr), undefined, `GRIDM${t.nr}X`));
  return out;
}

// ---------------------------------------------------------------- Übung
// Rechenweg-Feld nach erwarteter Länge: Formel, Einsetzen, Umrechnung und Ergebnis je 2 Zeilen
function rechenzeilen(q) {
  const schritte = (math(q.feedback).match(/=/g) || []).length;
  return Math.max(6, 2 * schritte + 3);
}
function rotate(arr, k) { k %= arr.length; return arr.slice(k).concat(arr.slice(0, k)); }
function exercise(q, i, solution) {
  const nr = `Ü${i + 1}`;
  const out = [];
  if (q.type === 'mc' || q.type === 'tf') {
    const opts = q.type === 'tf' ? [{ text: 'richtig', correct: q.answer }, { text: 'falsch', correct: !q.answer }] : rotate(q.options, i + 1);
    const multi = opts.filter((o) => o.correct).length > 1;
    out.push(...L.task(nr, dec(q.text) + (multi ? '' : ' Kreuzen Sie die richtige Antwort an.'), 2));
    if (!solution) out.push(...L.choices(opts.map((o) => dec(o.text))));
    else out.push(L.solution([opts.map((o, k) => (o.correct ? `${String.fromCharCode(97 + k)})  ${dec(o.text)}` : null)).filter(Boolean).join('   ·   '), math(q.feedback)]));
  } else if (q.type === 'match') {
    const right = rotate(q.pairs.map((p) => p[1]), 1);
    const letters = right.map((_, k) => String.fromCharCode(65 + k));
    out.push(...L.task(nr, `${dec(q.text)} Tragen Sie den passenden Buchstaben ein.`, 3));
    if (!solution) {
      out.push(L.dataTable(['Begriff', 'Buchstabe', 'Zuordnung'], q.pairs.map((p, k) => [dec(p[0]), '', `${letters[k]}   ${dec(right[k])}`]), [3300, 1400, 4370]));
    } else {
      out.push(L.solution(q.pairs.map((p) => `${dec(p[0])}  →  ${letters[right.indexOf(p[1])]}  (${dec(p[1])})`).concat([dec(q.feedback)])));
    }
  } else if (q.type === 'num') {
    out.push(...L.task(nr, `${dec(q.text)} Notieren Sie den Rechenweg.`, 3));
    const unitOf = (q.text.match(/ in ([^\s?]+)\?/) || [])[1] || '';
    out.push(solution ? L.solution([`Ergebnis: **${dec(q.answer)} ${unitOf}**`, math(q.feedback)]) : L.grid(rechenzeilen(q) + extra(nr), 'Rechenweg', `GRIDM${nr}X`));
  }
  return out;
}

// ---------------------------------------------------------------- Dokumente
(async () => {
  const quelle = Q.quellen.length ? { 1: `Aufgaben in Anlehnung an: ${Q.quellen.join('; ')}` } : {};
  const fnIds = Q.quellen.length ? [1] : [];
  const pflicht = Q.aufgaben.filter((t) => !t.nr.startsWith('Z'));
  const zeitAB = Math.ceil(pflicht.reduce((s, t) => s + (t.minutes || 0), 0) / 5) * 5;
  const zeitInfo = (Q.info_intro.match(/(\d+)\s*min/) || [])[1] || 15;
  const files = {};

  // Infoblatt
  const infoNotes = [];
  // Info als Folienbuch: die Folien genau wie in Moodle als Bilder untereinander (Folien-Handout ohne
  // Notizlinien – erarbeitet wird im Arbeitsblatt). Bilder erzeugt folien_bilder.py aus folien.html.
  const folDir = path.join(DIR, 'bilder', 'folien');
  const folien = fs.existsSync(folDir) ? fs.readdirSync(folDir).filter((f) => f.endsWith('.png')).sort() : [];
  // Seiten selbst planen: passt eine Folie nur knapp nicht mehr, wird sie um höchstens 20 % verkleinert statt umzubrechen
  // (Nutzbare Höhe A4 ≈ 682 pt, Titelblock ≈ 60 pt, je Folie ≈ 16 pt Abstand; 600 px Breite = 450 pt)
  const planFolien = () => {
    let rest = 682 - 60;
    return folien.map((f) => {
      const { w, h } = L.pngOrJpgSize(path.join(folDir, f));
      const hoehe = 450 * h / w;
      let skala = 1;
      if (hoehe + 16 > rest) {
        const s = (rest - 16) / hoehe;
        if (s >= 0.8) skala = s; else rest = 682;
      }
      rest -= hoehe * skala + 16;
      return Math.floor(600 * skala);
    });
  };
  const breiten = folien.length ? planFolien() : [];
  const infoBody = folien.length
    ? folien.flatMap((f, i) => [...L.image(path.join(folDir, f), breiten[i], undefined, false),
                                ...(i < folien.length - 1 ? [L.spacer(160)] : [])])   // kein Abstand nach der letzten Folie (sonst leere Seite)
    : infoElements(Q.info, infoNotes);
  const info = [null, ...infoBody];
  // QR-Codes: eigene Links aus anpassung.json zuerst, dann die Kompendium-Links der Info-Seite (ohne Doppelte)
  const links = [...(A.info?.links || []), ...(Q.weiterlesen || []).map((l) => ({ text: l.url.includes('elektronik-kompendium') ? `Elektronik-Kompendium: ${l.text}` : l.text, url: l.url }))]
    .filter((l, i, arr) => arr.findIndex((x) => x.url === l.url) === i);
  if (links.length) {
    info.push(L.h2('Weiterführende Informationen'));
    // keepNext: Überschrift und Satz nie allein am Seitenende, QR-Codes folgen direkt
    info.push(L.para(L.rich('Reichen die Informationen auf diesem Blatt nicht aus, finden Sie hier weitere Erklärungen:'), { spacing: { before: 0, after: 120, line: 336 }, keepNext: true }));
    if (folien.length) {   // Folien-Handout: QR-Codes kompakt nebeneinander (Link-Text steht schon auf der Folie)
      info.push(L.qrGrid(await Promise.all(links.map(async (l) => ({ png: await QRCode.toBuffer(l.url, { width: 300, margin: 1 }), label: l.text })))));
      // Word braucht nach einer Tabelle am Dokumentende einen Absatz – winzig halten, sonst entsteht bei vollem Seitenende
      // eine leere Zusatzseite
      info.push(L.para(L.run('', { size: 2 }), { spacing: { before: 0, after: 0, line: 40, lineRule: 'exact' } }));
    } else {
      for (const l of links) {
        info.push(L.qrRow(await QRCode.toBuffer(l.url, { width: 300, margin: 1 }), l.text, l.url));
        info.push(L.spacer(40));
      }
    }
  }
  info[0] = L.title(Q.titel, zeitInfo, infoNotes.length ? [1] : [], 'Infoblatt');
  files['Infoblatt'] = L.makeDoc([info], infoNotes.length ? { 1: infoNotes.join('; ') } : {});

  // Arbeitsblatt
  const einl = A.einleitung?.text || [Q.problem];
  const bild = A.einleitung?.bild ? L.image(abs(A.einleitung.bild), 150) : [L.para(L.run(''))];
  const ab = [
    L.title(Q.titel, zeitAB, fnIds, 'Arbeitsblatt'),
    L.h2('Einleitung'), ...(A.einleitung?.bild ? [L.sideBySide(einl.map((t) => L.text(t)), bild)] : einl.map((t) => L.text(t))),
    // bild_unten: großes Bild (z. B. Messdiagramm) in voller Breite unter dem Einleitungstext
    ...(A.einleitung?.bild_unten ? L.image(abs(A.einleitung.bild_unten), A.einleitung.bild_unten_breite || 560, undefined, false) : []),
    L.h2('Erarbeitung'), L.text([L.run('Material: ', { bold: true }), L.run(A.material || `Bearbeiten Sie die Aufgaben mit Hilfe des Infoblatts „${Q.titel}“.`)]),
  ];
  docName = 'Arbeitsblatt';
  Q.aufgaben.forEach((t) => ab.push(...taskElements(t)));
  files['Arbeitsblatt'] = L.makeDoc([ab], quelle);

  // Arbeitsblatt – Lösung
  const abl = [L.title(Q.titel, zeitAB, fnIds, 'Arbeitsblatt – Lösung'), L.h2('Erarbeitung')];
  Q.aufgaben.forEach((t) => {
    if (A.aufgaben?.[t.nr]?.weg) return;
    abl.push(...taskElements(t, false));
    // Papier-Ersatzaufgaben (z. B. statt LearningApp) bringen ihre Lösung in anpassung.json mit
    if (A.aufgaben?.[t.nr]?.loesung) { abl.push(L.solution(A.aufgaben[t.nr].loesung)); return; }
    const sol = Q.loesungen[t.nr] || [];
    const paras = paraLines(sol);
    if (paras.length) abl.push(L.solution(paras));
    sol.filter((b) => b.type === 'table').forEach((b) => abl.push(tableOf(b.rows)));
  });
  files['Arbeitsblatt - Lösung'] = L.makeDoc([abl], quelle);

  // Übung und Lösung
  const ueb = [L.title(Q.titel, 20, [], 'Übung'), L.text('Prüfen Sie Ihr Wissen. Die Aufgaben entsprechen dem Selbsttest in Moodle.')];
  const uel = [L.title(Q.titel, 20, [], 'Übung – Lösung')];
  docName = 'Übung';
  Q.fragen.forEach((q, i) => { ueb.push(...exercise(q, i, false)); uel.push(...exercise(q, i, true)); });
  files['Übung'] = L.makeDoc([ueb]);
  files['Übung - Lösung'] = L.makeDoc([uel]);

  // anpassung.json "nur": ["Arbeitsblatt"] – nur diese Blätter schreiben (z. B. Info bleibt in Moodle, Lösung nicht nötig)
  for (const [name, doc] of Object.entries(files).filter(([n]) => !A.nur || A.nur.includes(n))) {
    const f = path.join(DIR, `${PREFIX} - ${name}.docx`);
    fs.writeFileSync(f, await Packer.toBuffer(doc));
    console.log('geschrieben:', path.basename(f));
  }
})();
