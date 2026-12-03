// Layout-Bausteine für Papier-Arbeitsblätter. Schulkürzel, Autor und Logo: schule.json und assets/logo.png.
const fs = require('fs');
const path = require('path');
const {
  Document, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, BorderStyle, AlignmentType, ImageRun,
  Header, Footer, PageNumber, ShadingType, VerticalAlign, HeightRule, FootnoteReferenceRun, TabStopType, Tab,
  TableLayoutType, LeaderType,
} = require('docx');

const C = {
  navy: '1F3864', blue: '2E5597', title: '203864', grey: '7F7F7F', light: 'D9D9D9', grid: 'D0D0D0',
  head: '5B9BD5', row: 'DDEBF7', red: 'C00000', merke: 'EAF1FB',
};
const W = 9070;            // Satzspiegel A4 bei 2,5 cm Rand (DXA)
const GRID = 32;           // Kästchen pro Zeile (je ca. 0,5 cm)
const NONE = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const NOBORDERS = { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE };
const SCHULE = (() => { try { return JSON.parse(fs.readFileSync(path.join(__dirname, 'schule.json'), 'utf8')); } catch (e) { return {}; } })();
const LOGO = fs.readFileSync(path.join(__dirname, 'assets', 'logo.png'));
const LOGO_H = 54;                                            // Logohöhe in px, Breite nach Seitenverhältnis
const LOGO_W = Math.round(LOGO_H * LOGO.readUInt32BE(16) / LOGO.readUInt32BE(20));

// Zahlen und Einheiten nicht umbrechen („70 | 000“, „20 | K“): Tausendergruppen und „Zahl Einheit“ mit festem Leerzeichen
const UNIT = '(?:°C|K/A|A/K|kWh|kW|mA|mV|kΩ|Ω|K|A|V|W|s|min|h|%|mm|cm|m|Hz|bar|l)';
const nbsp = (t) => typeof t !== 'string' ? t : t
  .replace(/(\d) (?=\d{3}(?!\d))/g, '$1\u00A0')
  .replace(new RegExp('(\\d) (?=' + UNIT + '(?![\\wäöüÄÖÜß]))', 'g'), '$1\u00A0');
const run = (text, o = {}) => new TextRun({ text: nbsp(text), font: 'Calibri', size: 22, ...o });
// Moodle-Runs [[text, {b,i,sub,sup,code}], ...] oder String (mit **fett**) in TextRuns umwandeln
function rich(content, o = {}) {
  if (typeof content === 'string') {
    // **fett**, Tiefstellung als K_{PR} oder <sub>PR</sub>, Hochstellung als <sup>2</sup> (gleiche Schreibweise wie in den Grafiken)
    const teile = (t, oo) => t.split(/(_\{[^}]*\}|<sub>.*?<\/sub>|<sup>.*?<\/sup>)/).filter(Boolean).map((x) => {
      if (x.startsWith('_{')) return run(x.slice(2, -1), { ...oo, subScript: true });
      if (x.startsWith('<sub>')) return run(x.slice(5, -6), { ...oo, subScript: true });
      if (x.startsWith('<sup>')) return run(x.slice(5, -6), { ...oo, superScript: true });
      return run(x, oo);
    });
    return content.split(/(\*\*[^*]+\*\*)/).filter(Boolean).flatMap((s) =>
      s.startsWith('**') ? teile(s.slice(2, -2), { ...o, bold: true }) : teile(s, o));
  }
  return content.filter((r) => r[0] !== '\n').map(([s, f]) => run(s, {
    ...o, bold: f.b || o.bold, italics: f.i || o.italics, subScript: f.sub, superScript: f.sup,
    font: f.code ? 'Consolas' : 'Calibri', ...(f.klein ? { size: 16 } : {}),
  }));
}
// Runs an Zeilenumbrüchen in mehrere Absätze aufteilen
function lines(content) {
  if (typeof content === 'string') return [content];
  const out = [[]];
  content.forEach((r) => (r[0] === '\n' ? out.push([]) : out[out.length - 1].push(r)));
  return out.filter((l) => l.some((r) => r[0].trim()));
}
const para = (children, o = {}) => new Paragraph({ children: Array.isArray(children) ? children : [children], ...o });
const spacer = (after = 120) => para(run(''), { spacing: { before: 0, after } });

function cell(children, width, o = {}) {
  return new TableCell({
    children: Array.isArray(children) ? children : [children],
    width: { size: width, type: WidthType.DXA },
    borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, ...(o.borders || {}) },
    verticalAlign: o.valign || VerticalAlign.TOP,
    margins: o.margins || { top: 40, bottom: 40, left: 100, right: 100 },
    shading: o.fill ? { type: ShadingType.CLEAR, color: 'auto', fill: o.fill } : undefined,
    columnSpan: o.span,
  });
}
const table = (rows, widths, o = {}) => new Table({
  rows, columnWidths: widths, width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
  layout: TableLayoutType.FIXED, borders: o.borders || NOBORDERS,
});

// ---------- Kopf und Fuß ----------
function header(fach = 'Berufsfachliche Kompetenz', felder = ['Datum:', 'Name:', 'Fach:']) {
  // Drei Spalten, alle vertikal zentriert (Aufteilung und Höhen vorher unausgewogen).
  // Mitte: Datum/Name/Fach mit Schreiblinie (Tabulator mit Unterstrich-Füllzeichen bis zum Zellenende)
  const COLS = [2750, 3900, 2420];
  const feld = (t) => para([run(t, { size: 18, color: C.grey }), new TextRun({ children: [new Tab(), new Tab()], size: 18, color: 'BFBFBF' })], {
    tabStops: [{ type: TabStopType.LEFT, position: 720 }, { type: TabStopType.RIGHT, position: COLS[1] - 360, leader: LeaderType.UNDERSCORE }],
    spacing: { before: 30, after: 30 } });
  return new Header({
    children: [
      table([new TableRow({ children: [
        cell(para(run(fach, { color: C.grey, size: 22 })), COLS[0], { valign: VerticalAlign.CENTER, margins: { top: 0, bottom: 0, left: 0, right: 120 } }),
        cell(felder.map(feld), COLS[1],
          { valign: VerticalAlign.CENTER, borders: { left: { style: BorderStyle.SINGLE, size: 24, color: C.navy } }, margins: { top: 40, bottom: 40, left: 160, right: 200 } }),
        cell(para(new ImageRun({ type: 'png', data: LOGO, transformation: { width: LOGO_W, height: LOGO_H } }),
          { alignment: AlignmentType.RIGHT }), COLS[2], { valign: VerticalAlign.CENTER, margins: { top: 0, bottom: 0, left: 0, right: 0 } }),
      ] })], COLS),
      para(run(''), { border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: 'BFBFBF', space: 1 } }, spacing: { before: 60, after: 0 } }),
    ],
  });
}
function footer(kuerzel = SCHULE.kuerzel || '', ki = true) {
  return new Footer({
    children: [para([
      run(kuerzel, { size: 20, color: C.grey }),
      // KI-Transparenzhinweis (freiwillig nach Art. 50 KI-VO);
      // in Klassenarbeiten weggelassen
      ...(ki ? [run('  ·  mit KI-Unterstützung erstellt, von der Lehrkraft geprüft', { size: 14, color: C.grey })] : []),
      new TextRun({ font: 'Calibri', size: 20, color: C.grey, children: [new Tab(), 'Seite ', PageNumber.CURRENT, ' von ', PageNumber.TOTAL_PAGES] }),
    ], {
      tabStops: [{ type: TabStopType.RIGHT, position: W }],
      border: { top: { style: BorderStyle.SINGLE, size: 6, color: 'BFBFBF', space: 4 } },
    })],
  });
}

// ---------- Textelemente ----------
function title(text, minutes, footnoteIds = [], kick = null) {
  // kick: Blattart (INFOBLATT, ARBEITSBLATT …) über dem Titel in derselben Zelle – der Zeit-Kasten steht mittig neben beidem
  const left = [];
  if (kick) left.push(para(run(kick.toUpperCase(), { size: 18, color: C.grey, bold: true }), { spacing: { before: 0, after: 20 } }));
  left.push(para([run(text, { size: 32, color: C.title, bold: true }), ...footnoteIds.map((id) => new FootnoteReferenceRun(id))], { spacing: { before: 0, after: 0 } }));
  return table([new TableRow({ children: [
    cell(left, 7270, { valign: VerticalAlign.CENTER, margins: { top: 40, bottom: 40, left: 0, right: 100 } }),
    cell(para([run('Zeit:', { size: 20, color: C.grey }), run(`  ${minutes} Min`, { size: 20, color: C.grey, bold: true })]), 1800,
      { valign: VerticalAlign.CENTER, borders: { left: { style: BorderStyle.SINGLE, size: 18, color: 'A6A6A6' } }, margins: { top: 60, bottom: 60, left: 160, right: 0 } }),
  ] })], [7270, 1800]);
}
// Kopf einer Klassenarbeit (Stil der Arbeiten des Nutzers): Nummer + Thema links, Kasten mit Zeit/Punkten rechts
function pruefungskopf(nr, thema, zeit, punkte, hinweise = ['Erlaubte Hilfsmittel: Taschenrechner', 'Kein Bleistift!']) {
  const zeile = (l, r) => para([run(l, { size: 20, color: C.grey }), new TextRun({ children: [new Tab(), r || ''], size: 20, color: C.grey, bold: !!r })],
    { tabStops: [{ type: TabStopType.RIGHT, position: 2300 }], spacing: { before: 40, after: 40 } });
  const links = [
    para(run(nr, { size: 28, color: C.grey }), { spacing: { before: 0, after: 40 } }),
    para(run(thema, { size: 34, color: C.title, bold: true }), { spacing: { before: 0, after: 200 } }),
    ...hinweise.map((h) => para(run(h, { size: 21, bold: true }), { spacing: { before: 0, after: 40 } })),
    para(run('Viel Erfolg!', { size: 22 }), { spacing: { before: 160, after: 0 } }),
  ];
  return [table([new TableRow({ children: [
    cell(links, 6400, { margins: { top: 40, bottom: 40, left: 0, right: 200 } }),
    cell([zeile('Zeit:', `${zeit} Min`), zeile('Gesamtpunktzahl:', String(punkte)), zeile('Erreichte Punktzahl:'), zeile('Note:'), zeile('Schnitt:')], 2670,
      { borders: { left: { style: BorderStyle.SINGLE, size: 18, color: 'A6A6A6' } }, margins: { top: 60, bottom: 60, left: 200, right: 0 } }),
  ] })], [6400, 2670]),
    // Trennlinie zwischen Kopf und erster Aufgabe (Übergang war zu fließend)
    para(run(''), { border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: 'BFBFBF', space: 1 } }, spacing: { before: 280, after: 0 } }),
    spacer(200)];
}
// Aufgabenkopf einer Klassenarbeit: „Aufgabe 1 – Ethernet“ links, „(____ / 7 Punkte)“ rechts
function pruefungsaufgabe(nr, thema, punkte) {
  return table([new TableRow({ cantSplit: true, children: [
    cell(para(run(`Aufgabe ${nr} – ${thema}`, { size: 26, color: C.title, bold: true }), { keepNext: true, spacing: { before: 0, after: 0 } }), 6400,
      { margins: { top: 60, bottom: 20, left: 0, right: 100 } }),
    cell(para(run(`(_____ / ${punkte} Punkte)`, { size: 24, color: C.title, bold: true }), { alignment: AlignmentType.RIGHT, keepNext: true, spacing: { before: 0, after: 0 } }), 2670,
      { margins: { top: 60, bottom: 20, left: 0, right: 0 } }),
  ] })], [6400, 2670]);
}
const seitenumbruch = () => new Paragraph({ children: [], pageBreakBefore: true });
const kicker = (text) => para(run(text.toUpperCase(), { size: 18, color: C.grey, bold: true }), { spacing: { before: 0, after: 0 } });
const h2 = (text) => para(run(text, { size: 28, color: C.title, bold: true }), { spacing: { before: 320, after: 120 }, keepNext: true });
const h3 = (text) => para(run(text, { size: 22, color: C.title, bold: true }), { spacing: { before: 200, after: 80 }, keepNext: true });
const text = (t, o = {}) => para(Array.isArray(t) && t.length && !Array.isArray(t[0]) ? t : rich(t, o), { spacing: { before: 0, after: 120, line: 336 } });
const bullets = (items) => items.map((t) => para(run(`•  ${t}`), { indent: { left: 360, hanging: 220 }, spacing: { after: 60, line: 300 } }));

// Aufgabe: blauer Balken links, Zeit rechts. content: Liste aus Strings oder Moodle-Runs
function task(nr, content, minutes, heading) {
  const items = (Array.isArray(content) && !(content.length && Array.isArray(content[0]) && typeof content[0][0] === 'string')) ? content : [content];
  const body = [];
  if (heading) body.push(para([run(`${nr} | `, { color: C.blue, bold: true }), run(heading, { color: C.blue, bold: true })], { keepNext: true, spacing: { before: 0, after: 40, line: 288 } }));
  items.forEach((c, i) => lines(c).forEach((l, j) => body.push(para(
    [...(!heading && i === 0 && j === 0 ? [run(`${nr} | `, { color: C.blue, bold: true })] : []), ...rich(l, { color: C.blue })],
    { keepNext: true, spacing: { before: 0, after: 40, line: 288 } }))));
  return [spacer(60), table([new TableRow({ cantSplit: true, children: [
    cell(body, 7670, { borders: { left: { style: BorderStyle.SINGLE, size: 24, color: C.navy } }, margins: { top: 40, bottom: 40, left: 140, right: 140 } }),
    cell(para(run(minutes ? `${minutes} Min` : '', { color: C.grey }), { alignment: AlignmentType.CENTER, keepNext: true }), 1400,
      { valign: VerticalAlign.CENTER, borders: { left: { style: BorderStyle.SINGLE, size: 6, color: C.grey } } }),
  ] })], [7670, 1400]), para(run(''), { keepNext: true, spacing: { before: 0, after: 60 } })];
}

// Kästchenfeld wie auf Papier, optional mit Beschriftung in der ersten Zeile
function grid(rows, label, marker) {
  const b = { style: BorderStyle.SINGLE, size: 4, color: C.grid };
  const cw = Math.floor(W / GRID);
  const trs = [];
  for (let r = 0; r < rows; r++) {
    if (r === 0 && label) {
      trs.push(new TableRow({ height: { value: 284, rule: HeightRule.EXACT }, children: [
        cell(para([run(label, { size: 16, color: C.grey }), ...(marker ? [run(` ${marker}`, { size: 2, color: 'FFFFFF' })] : [])], { keepNext: true, spacing: { before: 0, after: 0 } }), cw * GRID, { span: GRID, margins: { top: 0, bottom: 0, left: 60, right: 0 }, borders: { top: b, bottom: b, left: b, right: b } }),
      ] }));
      continue;
    }
    // Karofeld ohne keepNext: lange Felder dürfen am Seitenende umbrechen. Hängt das ganze Feld zusammen,
    // springt es als Block auf die nächste Seite und hinterlässt bis zu 1,5 Seiten Leerraum je Blatt.
    trs.push(new TableRow({ cantSplit: true, height: { value: 284, rule: HeightRule.EXACT },
      children: Array.from({ length: GRID }, (_, k) => cell(para(run(r === 0 && k === 0 && marker && !label ? marker : '', { size: 2, color: 'FFFFFF' }), { keepNext: false, spacing: { before: 0, after: 0 } }), cw, { margins: { top: 0, bottom: 0, left: 0, right: 0 }, borders: { top: b, bottom: b, left: b, right: b } })) }));
  }
  return new Table({ rows: trs, columnWidths: Array(GRID).fill(cw), width: { size: cw * GRID, type: WidthType.DXA }, layout: TableLayoutType.FIXED,
    borders: { top: b, bottom: b, left: b, right: b, insideHorizontal: b, insideVertical: b } });
}

// Lösungsfeld: rote Schrift im grauen Rahmen
function solution(lines) {
  const b = { style: BorderStyle.SINGLE, size: 6, color: 'A6A6A6' };
  const items = (Array.isArray(lines) && !(lines.length && Array.isArray(lines[0]) && typeof lines[0][0] === 'string')) ? lines : [lines];
  const ps = [];
  items.forEach((c) => (typeof c === 'string' ? [c] : module.exports.lines(c)).forEach((l) =>
    ps.push(para(rich(l, { color: C.red, size: 24 }), { keepLines: true, spacing: { after: 60, line: 300 } }))));
  return table([new TableRow({ cantSplit: true, children: [cell(ps, W, { margins: { top: 100, bottom: 100, left: 160, right: 160 }, borders: { top: b, bottom: b, left: b, right: b } })] })], [W],
  { borders: { top: b, bottom: b, left: b, right: b, insideHorizontal: NONE, insideVertical: NONE } });
}

// Datentabelle: blauer Kopf, hellblaue Zeilen
// hoehe (twip, optional): Mindesthöhe der Datenzeilen – für Ausfülltabellen, in die von Hand geschrieben wird
function dataTable(head, rows, widths, hoehe) {
  widths = widths || head.map(() => Math.floor(W / head.length));
  const wb = { style: BorderStyle.SINGLE, size: 6, color: 'FFFFFF' };
  const mk = (vals, i, isHead) => new TableRow({ tableHeader: isHead, cantSplit: true,
    ...(hoehe && !isHead ? { height: { value: hoehe, rule: HeightRule.ATLEAST } } : {}), children: vals.map((v, k) =>
    cell(para(rich(v, { bold: isHead, color: isHead ? 'FFFFFF' : '000000', size: 20 }), { spacing: { after: 0 }, keepNext: i < rows.length || isHead }), widths[k],
      { fill: isHead ? C.head : ((i - 1) % 2 === 0 ? C.row : 'FFFFFF'), margins: { top: 60, bottom: 60, left: 100, right: 100 } })) });
  // keepNext bis zur vorletzten Zeile: Word hält die Tabelle auf einer Seite (Ausfülltabellen nicht zerreißen)
  return new Table({ rows: [mk(head, 0, true), ...rows.map((r, i) => mk(r, i + 1, false))], columnWidths: widths,
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, layout: TableLayoutType.FIXED,
    borders: { top: wb, bottom: wb, left: wb, right: wb, insideHorizontal: wb, insideVertical: wb } });
}

// Hinweis- bzw. Merke-Kasten
function box(label, content, fill = C.merke) {
  const body = (Array.isArray(content) ? content : [content]);
  return table([new TableRow({ cantSplit: true, children: [cell(body.map((t, i) =>
    para([...(i === 0 && label ? [run(`${label} `, { bold: true, color: C.title })] : []), ...rich(t)], { spacing: { after: 60, line: 300 } })), W,
  { fill, borders: { left: { style: BorderStyle.SINGLE, size: 24, color: C.navy } }, margins: { top: 100, bottom: 100, left: 180, right: 160 } })] })], [W]);
}

// Bild aus Datei oder gestrichelter Platzhalter
function image(file, widthPx, caption, keep = !caption) {
  const out = [];
  if (file && fs.existsSync(file)) {
    const ext = path.extname(file).slice(1).replace('jpeg', 'jpg');
    const { w, h } = pngOrJpgSize(file);
    out.push(para(new ImageRun({ type: ext, data: fs.readFileSync(file), transformation: { width: widthPx, height: Math.round(widthPx * h / w) } }),
      { alignment: AlignmentType.CENTER, keepNext: keep, spacing: { before: 120, after: 40 } }));
  } else {
    const d = { style: BorderStyle.DASHED, size: 8, color: 'E67E22' };
    out.push(table([new TableRow({ height: { value: 1400, rule: HeightRule.ATLEAST }, children: [cell(para(run(`Bild: ${file || caption}`, { color: 'E67E22', size: 20 }),
      { alignment: AlignmentType.CENTER }), Math.round(widthPx * 15), { valign: VerticalAlign.CENTER, borders: { top: d, bottom: d, left: d, right: d } })] })], [Math.round(widthPx * 15)],
    { borders: { top: d, bottom: d, left: d, right: d, insideHorizontal: NONE, insideVertical: NONE } }));
  }
  if (caption) out.push(para(run(caption, { size: 18, color: C.grey, italics: true }), { alignment: AlignmentType.CENTER, spacing: { after: 160 } }));
  return out;
}
// Abbildung aus Moodle: ein oder mehrere Bilder nebeneinander, darunter die Bildunterschrift (inkl. Quelle, klein und grau)
function figure(imgs, caption, maxWidth = 400) {
  const ok = imgs.filter((i) => fs.existsSync(i.file));
  if (!ok.length) return [];
  // ein Bild ohne feste Breite (in Moodle 100 %, z. B. Datenblatt) → volle Satzbreite, damit Kleingedrucktes lesbar bleibt
  const full = ok.length === 1 && !ok[0].width;
  const each = full ? 600 : Math.min(maxWidth, Math.floor((580 - 12 * (ok.length - 1)) / ok.length));
  const runs = [];
  ok.forEach((i, k) => {
    const ext = path.extname(i.file).slice(1).toLowerCase().replace('jpeg', 'jpg');
    const { w, h } = pngOrJpgSize(i.file);
    const width = Math.min(each, i.width ? Math.round(i.width * 0.9) : each);
    if (k) runs.push(run('    '));
    runs.push(new ImageRun({ type: ext, data: fs.readFileSync(i.file), transformation: { width, height: Math.round(width * h / w) } }));
  });
  const out = [para(runs, { alignment: AlignmentType.CENTER, keepNext: !!caption, spacing: { before: 120, after: 40 } })];
  if (caption) out.push(para(run(caption, { size: 16, color: C.grey, italics: true }), { alignment: AlignmentType.CENTER, spacing: { after: 160 } }));
  return out;
}
function pngOrJpgSize(file) {
  const b = fs.readFileSync(file);
  if (b[0] === 0x89) return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
  let i = 2;
  while (i < b.length) {
    const m = b[i + 1]; const len = b.readUInt16BE(i + 2);
    if (m >= 0xC0 && m <= 0xC3) return { h: b.readUInt16BE(i + 5), w: b.readUInt16BE(i + 7) };
    i += 2 + len;
  }
  return { w: 4, h: 3 };
}

// Text links, Bild rechts
function sideBySide(leftParas, rightParas, split = 5870) {
  return table([new TableRow({ children: [cell(leftParas, split, { margins: { top: 0, bottom: 0, left: 0, right: 200 } }),
    cell(rightParas, W - split, { valign: VerticalAlign.CENTER })] })], [split, W - split]);
}

// Ankreuzen
const choices = (opts) => opts.map((o, i) => para(rich(`☐   ${String.fromCharCode(97 + i)})  ${o}`), { indent: { left: 420 }, spacing: { after: 60 } }));   // rich: Tiefstellung in Antworten

// Weiterführende Informationen mit QR-Code
function qrRow(pngBuffer, label, url) {
  return table([new TableRow({ cantSplit: true, children: [
    cell(para(new ImageRun({ type: 'png', data: pngBuffer, transformation: { width: 70, height: 70 } }), { keepNext: true }), 1500, { valign: VerticalAlign.CENTER }),
    cell([para(run(label, { bold: true }), { spacing: { after: 20 } }), para(run(url, { size: 18, color: C.grey }))], W - 1500, { valign: VerticalAlign.CENTER }),
  ] })], [1500, W - 1500]);
}

// QR-Codes zu zweit nebeneinander (kompakter, z. B. unter einem Folien-Handout): items = [{png, label}]
function qrGrid(items) {
  const half = Math.floor(W / 2);
  const zelle = (it) => it ? [
    table([new TableRow({ children: [
      cell(para(new ImageRun({ type: 'png', data: it.png, transformation: { width: 64, height: 64 } })), 1250, { valign: VerticalAlign.CENTER }),
      cell(para(run(it.label, { bold: true, size: 19 })), half - 1350, { valign: VerticalAlign.CENTER }),
    ] })], [1250, half - 1350])] : [para(run(''))];
  const rows = [];
  for (let i = 0; i < items.length; i += 2) {
    rows.push(new TableRow({ cantSplit: true, children: [cell(zelle(items[i]), half), cell(zelle(items[i + 1]), W - half)] }));
  }
  return table(rows, [half, W - half]);
}

// opts: fach/felder für den Kopf (Klassenarbeit: „BFK“ und Datum/Name/Klasse), kuerzel für den Fuß
// opts.ki: false lässt den KI-Hinweis im Fuß weg (Klassenarbeiten)
function makeDoc(sections, footnotes = {}, opts = {}) {
  return new Document({
    creator: SCHULE.autor || '', styles: { default: { document: { run: { font: 'Calibri', size: 22 } } } },
    footnotes: Object.fromEntries(Object.entries(footnotes).map(([k, v]) => [k, { children: [para(run(v, { size: 16 }))] }])),
    sections: sections.map((children) => ({
      properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1900, bottom: 1300, left: 1418, right: 1418, header: 520, footer: 500, ...(opts.rand || {}) } } },
      headers: { default: header(opts.fach, opts.felder) }, footers: { default: footer(opts.kuerzel, opts.ki !== false) }, children,
    })),
  });
}

module.exports = { C, W, run, rich, lines, para, spacer, title, pruefungskopf, pruefungsaufgabe, seitenumbruch, kicker, h2, h3, text, bullets, task, grid, solution, dataTable, box, image, figure, sideBySide, choices, qrRow, qrGrid, makeDoc, pngOrJpgSize };
