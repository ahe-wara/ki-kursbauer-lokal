// Beispiel einer Klassenarbeit (frei erfunden, nur zum Zeigen des Formats). Bauen im Ordner arbeitsblaetter/generator:
//   node build_ka.js BEISPIEL/KA1   →   powershell -File to_pdf.ps1 -Folder <voller Pfad zu BEISPIEL/KA1>
// Transferaufgaben (über reines Wiedergeben hinaus): 1 c), 2 b).
module.exports = {
  datei: 'Klassenarbeit 1 - Beispiel Elektrotechnik',
  nr: 'Klassenarbeit Nr. 1',
  thema: 'Grundlagen der Elektrotechnik (Beispiel)',
  zeit: 20,
  karoseiten: 2,
  hinweise: ['Erlaubte Hilfsmittel: Taschenrechner', 'Kein Bleistift!',
             'Schreiben Sie Ihre Antworten auf den Antwortbogen, tragen Sie auf jeder Seite Ihren Namen ein und notieren Sie immer die Aufgabennummer.'],
  aufgaben: [
    {
      thema: 'Ohmsches Gesetz', punkte: 6,
      bloecke: [
        { t: 'Eine Betriebs-LED einer Steuerung wird über einen Vorwiderstand an 5 V betrieben. An der LED fallen 2 V ab, es fließen 10 mA.' },
        { items: [
            ['Berechnen Sie den Vorwiderstand.', 3],
            ['Geben Sie die Leistung an, die im Vorwiderstand umgesetzt wird.', 2],
            ['Beurteilen Sie, ob ein Widerstand mit 0,125 W Belastbarkeit ausreicht.', 1],
          ],
          loesung: [
            'a) U<sub>R</sub> = 5 V − 2 V = 3 V; R = 3 V / 10 · 10⁻³ A = **300 Ω** (Ansatz 1 P, Spannung 1 P, Ergebnis 1 P)',
            'b) P = 3 V · 10 · 10⁻³ A = **30 mW** (Formel 1 P, Ergebnis 1 P)',
            'c) **Reicht aus**, weil 30 mW < 125 mW (1 P)',
          ] },
      ],
    },
    {
      thema: 'Messen', punkte: 4,
      bloecke: [
        { t: 'Eine Auszubildende soll den Strom durch die LED aus Aufgabe 1 messen.' },
        { items: [
            ['Beschreiben Sie, wie das Messgerät in den Stromkreis geschaltet wird.', 2],
            ['Begründen Sie, warum ein Strommessgerät einen sehr kleinen Innenwiderstand haben muss.', 2],
          ],
          loesung: [
            'a) **In Reihe** zur LED, der Stromkreis wird dafür aufgetrennt (je 1 P)',
            'b) Der Innenwiderstand liegt **in Reihe** im Stromkreis; ist er groß, **verringert** er den Strom und **verfälscht** die Messung (je 1 P)',
          ] },
      ],
    },
  ],
};
