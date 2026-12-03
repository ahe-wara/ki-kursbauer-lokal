"""Einfache SVG-Zeichenhilfe für eigene Erklärgrafiken (weißer Grund, PNG über PyMuPDF).

Kästen mit blauem Rand, graue Beschriftungen, nummerierte Schritte.
Farbcode Kryptografie (fest, damit Schüler ihn wiedererkennen): ÖFFENTLICH grün, PRIVAT rot, SITZUNG blau, ANGREIFER lila.

    import sys; sys.path.insert(0, 'tools'); from zeichnen import *
    b = Bild(1000, 600); b.person(100, 200, 'Alice'); b.schluessel(200, 200, OEFFENTLICH, 'öffentlich'); b.speichern(pfad)
"""
import math
import re
from html import escape
import fitz

BLAU, ROT, GRAU, GRUEN, LILA, ORANGE = '#2e5597', '#c0392b', '#6c757d', '#1e8449', '#8e44ad', '#d35400'
OEFFENTLICH, PRIVAT, SITZUNG, ANGREIFER = GRUEN, ROT, BLAU, LILA


_SUB = re.compile(r'_\{([^}]*)\}')
_UNI_SUB = str.maketrans({'ₐ': '_{a}', 'ₑ': '_{e}', 'ₒ': '_{o}', 'ₓ': '_{x}', 'ₕ': '_{h}', 'ₖ': '_{k}', 'ₗ': '_{l}', 'ₘ': '_{m}',
                          'ₙ': '_{n}', 'ₚ': '_{p}', 'ₛ': '_{s}', 'ₜ': '_{t}', 'ᵢ': '_{i}', 'ᵣ': '_{r}', 'ᵤ': '_{u}', 'ᵥ': '_{v}',
                          '₀': '_{0}', '₁': '_{1}', '₂': '_{2}', '₃': '_{3}', '₄': '_{4}', '₅': '_{5}', '₆': '_{6}', '₇': '_{7}',
                          '₈': '_{8}', '₉': '_{9}'})


def text_breite(s, size=16, weight='normal', family='Helvetica'):
    """Breite eines Textes in px (mit Markup K_{PR}), gemessen wie MuPDF rendert."""
    s = re.sub(r'\}_\{', '', s.translate(_UNI_SUB))
    font = fitz.Font('cour' if family == 'Courier' else ('hebo' if str(weight) in ('bold', '700') else 'helv'))
    klein, pos, b = round(size * 0.72, 1), 0, 0.0
    for m in _SUB.finditer(s):
        b += font.text_length(s[pos:m.start()], fontsize=size) + font.text_length(m.group(1), fontsize=klein)
        pos = m.end()
    return b + font.text_length(s[pos:], fontsize=size)


def svg_text(x, y, s, size=16, anchor='start', fill='#222', weight='normal', family='Helvetica', extra='', maxw=None):
    """SVG-<text> mit echter Tiefstellung. Schreibweise: K_{PR}, T_{n}, y_{P} (Unicode-Tiefstellungen wie Kₛ werden umgewandelt).
    MuPDF setzt bei text-anchor='middle'/'end' jedes <tspan> einzeln – deshalb wird die Breite hier gemessen und linksbündig gesetzt.
    maxw: höchstens so breit – längere Texte (z. B. Diagrammtitel) werden kleiner gesetzt statt abgeschnitten."""
    if maxw:
        breite = text_breite(s, size, weight, family)
        if breite > maxw:
            size = round(size * maxw / breite, 1)
    s = s.translate(_UNI_SUB)
    s = re.sub(r'\}_\{', '', s)                                  # K_{P}_{R} → K_{PR}
    teile, pos = [], 0
    for m in _SUB.finditer(s):
        if m.start() > pos:
            teile.append((s[pos:m.start()], False))
        teile.append((m.group(1), True))
        pos = m.end()
    if pos < len(s):
        teile.append((s[pos:], False))
    kopf = (f"font-family='{family}' font-size='{size}' font-weight='{weight}' fill='{fill}' {extra}").strip()
    if not any(sub for _, sub in teile):
        return f"<text x='{x:.1f}' y='{y:.1f}' {kopf} text-anchor='{anchor}'>{escape(s)}</text>"
    font = fitz.Font('cour' if family == 'Courier' else ('hebo' if str(weight) in ('bold', '700') else 'helv'))
    klein, d = round(size * 0.72, 1), round(size * 0.3, 1)
    breite = sum(font.text_length(t, fontsize=klein if sub else size) for t, sub in teile)
    x0 = x - (breite / 2 if anchor == 'middle' else breite if anchor == 'end' else 0)
    h, tief = '', False
    for t, sub in teile:
        if sub and not tief:
            h += f"<tspan dy='{d}' font-size='{klein}'>{escape(t)}</tspan>"; tief = True
        elif sub:
            h += f"<tspan font-size='{klein}'>{escape(t)}</tspan>"
        elif tief:
            h += f"<tspan dy='{-d}'>{escape(t)}</tspan>"; tief = False
        else:
            h += escape(t)
    return f"<text x='{x0:.1f}' y='{y:.1f}' {kopf} xml:space='preserve'>{h}</text>"


class Bild:
    def __init__(self, w, h):
        self.w, self.h, self.o = w, h, [f"<rect width='{w}' height='{h}' fill='#ffffff'/>"]

    # ---------------------------------------------------------------- Grundformen
    def text(self, x, y, s, size=16, weight='normal', fill='#222', anchor='middle', mono=False):
        fam = 'Courier' if mono else 'Helvetica'
        if '_{' in s:                                              # Tiefstellung (K_{PR}) – siehe svg_text()
            self.o.append(svg_text(x, y, s, size, anchor, fill, weight, fam))
            return
        self.o.append(f"<text x='{x:.1f}' y='{y:.1f}' font-family='{fam}' font-size='{size}' font-weight='{weight}' fill='{fill}' "
                      + ("xml:space='preserve' " if mono else '')
                      + f"text-anchor='{anchor}'>{escape(s)}</text>")

    def zeilen(self, x, y, zeilen, size=15, weight='normal', fill='#222', anchor='middle', abstand=None):
        abstand = abstand or size * 1.3
        for i, z in enumerate(zeilen):
            self.text(x, y + i * abstand, z, size, weight, fill, anchor)

    def rect(self, x, y, w, h, fill='#ffffff', stroke=BLAU, breite=2.5, rx=10, gestrichelt=False):
        dash = " stroke-dasharray='8 6'" if gestrichelt else ''
        self.o.append(f"<rect x='{x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h:.1f}' rx='{rx}' fill='{fill}' stroke='{stroke}' "
                      f"stroke-width='{breite}'{dash}/>")

    def kreis(self, x, y, r, fill='#ffffff', stroke='none', breite=2):
        self.o.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{breite}'/>")

    def poly(self, pts, fill, stroke='none', breite=2):
        self.o.append("<polygon points='" + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f"' fill='{fill}' stroke='{stroke}' stroke-width='{breite}'/>")

    def zone(self, x, y, w, h, titel, fill='#f4f6f9', stroke='#c0c7cf', gestrichelt=False):
        self.rect(x, y, w, h, fill, stroke, 2, 14, gestrichelt)
        if titel:
            self.text(x + 16, y + 28, titel, 18, 'bold', '#44505c', 'start')

    def box(self, x, y, w, h, zeilen, farbe=BLAU, fill='#ffffff', gestrichelt=False, size=16):
        self.rect(x, y, w, h, fill, farbe, 2.5, 10, gestrichelt)
        n = len(zeilen)
        for i, z in enumerate(zeilen):
            self.text(x + w / 2, y + h / 2 + (i - (n - 1) / 2) * (size + 4) + size * 0.35, z, size if i == 0 else size - 2,
                      'bold' if i == 0 else 'normal', '#222' if i == 0 else '#444')

    def linie(self, pts, farbe='#333', breite=3, ende=True, start=False, gestrichelt=False):
        dash = " stroke-dasharray='9 6'" if gestrichelt else ''
        self.o.append("<polyline points='" + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f"' fill='none' stroke='{farbe}' "
                      f"stroke-width='{breite}'{dash}/>")

        def spitze(p1, p2):
            a = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
            self.poly([p2, (p2[0] - 15 * math.cos(a - 0.4), p2[1] - 15 * math.sin(a - 0.4)),
                       (p2[0] - 15 * math.cos(a + 0.4), p2[1] - 15 * math.sin(a + 0.4))], farbe)
        if ende:
            spitze(pts[-2], pts[-1])
        if start:
            spitze(pts[1], pts[0])

    def label(self, x, y, s, farbe='#444', rand='#c0c7cf', size=14, fill='#ffffff', weight='normal'):
        w = size * 0.56 * len(s) + 16
        self.rect(x - w / 2, y - size + 1, w, size + 10, fill, rand, 1.2, 6)
        self.text(x, y + 4, s, size, weight, farbe)

    def nummer(self, x, y, n, farbe=BLAU, r=16):
        self.kreis(x, y, r, farbe)
        self.text(x, y + 6, str(n), 17, 'bold', '#ffffff')

    # ---------------------------------------------------------------- Symbole
    def schluessel(self, x, y, farbe, text=None, s=1.0):
        """Schlüssel waagerecht, Griff links bei (x, y)."""
        self.kreis(x, y, 12 * s, '#ffffff', farbe, 6 * s)
        self.o.append(f"<rect x='{x + 11 * s:.1f}' y='{y - 3.5 * s:.1f}' width='{36 * s:.1f}' height='{7 * s:.1f}' fill='{farbe}'/>")
        for dx in (30, 40):
            self.o.append(f"<rect x='{x + dx * s:.1f}' y='{y + 3 * s:.1f}' width='{5 * s:.1f}' height='{8 * s:.1f}' fill='{farbe}'/>")
        if text:
            self.text(x + 18 * s, y + 30 * s, text, 13, 'bold', farbe)

    def schloss(self, x, y, farbe=GRAU, offen=False, s=1.0):
        """Vorhängeschloss, Mittelpunkt des Körpers bei (x, y)."""
        bx = x + (9 * s if offen else 0)
        self.o.append(f"<path d='M {bx - 10 * s:.1f} {y - 10 * s:.1f} L {bx - 10 * s:.1f} {y - 22 * s:.1f} A {10 * s:.1f} {10 * s:.1f} 0 0 1 "
                      f"{bx + 10 * s:.1f} {y - 22 * s:.1f} L {bx + 10 * s:.1f} {y - (18 if offen else 10) * s:.1f}' fill='none' "
                      f"stroke='{farbe}' stroke-width='{5 * s:.1f}'/>")
        self.rect(x - 17 * s, y - 12 * s, 34 * s, 28 * s, farbe, farbe, 1, 4)
        self.kreis(x, y, 4 * s, '#ffffff')

    def lupe(self, x, y, farbe=OEFFENTLICH, text=None, s=1.0):
        """Lupe als Prüfwerkzeug (öffentlicher Schlüssel bei Signaturen), Glasmitte bei (x, y)."""
        self.kreis(x, y, 13 * s, '#ffffff', farbe, 5 * s)
        self.o.append(f"<line x1='{x + 9 * s:.1f}' y1='{y + 9 * s:.1f}' x2='{x + 24 * s:.1f}' y2='{y + 24 * s:.1f}' stroke='{farbe}' "
                      f"stroke-width='{7 * s:.1f}' stroke-linecap='round'/>")
        if text:
            self.text(x + 6 * s, y + 44 * s, text, 13, 'bold', farbe)

    def siegel(self, x, y, farbe=PRIVAT, r=17):
        """Stempel-/Siegelabdruck (= Signatur), Mitte bei (x, y)."""
        self.kreis(x, y, r, farbe)
        self.kreis(x, y, r * 0.65, 'none', '#ffffff', max(1.5, r / 8))

    def stempel(self, x, y, farbe=PRIVAT, text=None, s=1.0):
        """Stempel = privater Schlüssel beim Signieren (nur der Besitzer hat ihn), Mitte der Stempelplatte bei (x, y)."""
        self.kreis(x, y - 30 * s, 9 * s, farbe)
        self.o.append(f"<rect x='{x - 4.5 * s:.1f}' y='{y - 24 * s:.1f}' width='{9 * s:.1f}' height='{15 * s:.1f}' fill='{farbe}'/>")
        self.rect(x - 20 * s, y - 11 * s, 40 * s, 13 * s, farbe, farbe, 1, 3 * s)
        self.o.append(f"<rect x='{x - 17 * s:.1f}' y='{y + 2 * s:.1f}' width='{34 * s:.1f}' height='{5 * s:.1f}' fill='#555555'/>")
        if text:
            self.text(x, y + 28 * s, text, 13, 'bold', farbe)

    def muster(self, x, y, farbe=OEFFENTLICH, text=None, s=1.0):
        """Musterabdruck = öffentlicher Schlüssel beim Prüfen einer Signatur (Vergleichsvorlage für alle), Kartenmitte bei (x, y)."""
        self.rect(x - 21 * s, y - 25 * s, 42 * s, 52 * s, '#ffffff', farbe, 2.5 * s, 4 * s)
        self.siegel(x, y - 6 * s, farbe, 13 * s)
        self.text(x, y + 20 * s, 'Muster', 10 * s, 'bold', farbe)
        if text:
            self.text(x, y + 46 * s, text, 13, 'bold', farbe)

    def oeffentlich(self, x, y, farbe=OEFFENTLICH, text=None, s=1.0, zu=False):
        """Öffentlicher Schlüssel als Vorhängeschloss (offen = noch nicht benutzt, zu = etwas damit verschlossen)."""
        self.schloss(x, y, farbe, offen=not zu, s=s)
        if text:
            self.text(x, y + 36 * s, text, 13, 'bold', farbe)

    def dokument(self, x, y, zeilen=None, farbe=GRAU, w=90, h=110, fill='#ffffff', titel=None, mono=False):
        """Blatt mit Eselsohr, linke obere Ecke bei (x, y)."""
        self.poly([(x, y), (x + w - 22, y), (x + w, y + 22), (x + w, y + h), (x, y + h)], fill, farbe, 2.5)
        self.poly([(x + w - 22, y), (x + w - 22, y + 22), (x + w, y + 22)], '#e9ecef', farbe, 2)
        if titel:
            self.text(x + w / 2, y - 10, titel, 14, 'bold', '#333')
        for i, z in enumerate(zeilen or []):
            self.text(x + w / 2, y + 40 + i * 20, z, 14, 'bold' if not mono else 'normal', '#333', mono=mono)

    def person(self, x, y, name, farbe=BLAU):
        """Person, Kopfmitte bei (x, y)."""
        self.kreis(x, y, 18, farbe)
        self.o.append(f"<path d='M {x - 30} {y + 62} Q {x - 30} {y + 24} {x} {y + 24} Q {x + 30} {y + 24} {x + 30} {y + 62} Z' fill='{farbe}'/>")
        self.text(x, y + 86, name, 16, 'bold', farbe)

    def server(self, x, y, name, farbe=BLAU, w=90):
        """Server-Turm, linke obere Ecke bei (x, y)."""
        for i in range(3):
            self.rect(x, y + i * 30, w, 26, '#ffffff', farbe, 2.5, 5)
            self.kreis(x + w - 14, y + 13 + i * 30, 4, farbe)
            self.o.append(f"<rect x='{x + 10}' y='{y + 11 + i * 30}' width='{w - 40}' height='4' fill='{farbe}'/>")
        self.text(x + w / 2, y + 112, name, 16, 'bold', farbe)

    def browser(self, x, y, name, farbe=BLAU, w=110, h=80):
        self.rect(x, y, w, h, '#ffffff', farbe, 2.5, 6)
        self.o.append(f"<rect x='{x}' y='{y}' width='{w}' height='18' fill='{farbe}'/>")
        for i in range(3):
            self.kreis(x + 12 + i * 12, y + 9, 3.5, '#ffffff')
        self.text(x + w / 2, y + h + 22, name, 16, 'bold', farbe)

    def gebaeude(self, x, y, name, farbe=ORANGE, w=120):
        """Zertifizierungsstelle als Gebäude, linke obere Ecke des Dachs bei (x, y)."""
        self.poly([(x - 10, y + 40), (x + w / 2, y), (x + w + 10, y + 40)], farbe)
        self.rect(x, y + 40, w, 70, '#fdf2e3', farbe, 2.5, 2)
        self.rect(x + w / 2 - 14, y + 70, 28, 40, farbe, farbe, 1, 2)
        for dx in (15, w - 35):
            self.rect(x + dx, y + 55, 20, 18, '#ffffff', farbe, 2, 2)
        self.text(x + w / 2, y + 134, name, 16, 'bold', farbe)

    def zertifikat(self, x, y, zeilen, farbe=ORANGE, w=190, h=120, schluesselfarbe=OEFFENTLICH, siegel=True, schluessel='schloss'):
        """Zertifikat-Karte mit öffentlichem Schlüssel (Schloss beim Server, Musterabdruck bei einer CA) und Siegel (Signatur der CA)."""
        self.rect(x, y, w, h, '#fffaf2', farbe, 2.5, 8)
        self.o.append(f"<rect x='{x}' y='{y}' width='{w}' height='24' rx='8' fill='{farbe}'/>")
        self.text(x + w / 2, y + 17, 'Zertifikat', 15, 'bold', '#ffffff')
        for i, z in enumerate(zeilen):
            self.text(x + 12, y + 46 + i * 19, z, 13, 'normal', '#333', 'start')
        if schluessel == 'muster':
            self.muster(x + 28, y + h - 24, schluesselfarbe, s=0.55)
        else:
            self.oeffentlich(x + 26, y + h - 16, schluesselfarbe, s=0.6)
        if siegel:
            self.siegel(x + w - 26, y + h - 24)
            self.text(x + w - 26, y + h + 15, 'Signatur CA', 11, 'bold', PRIVAT)

    def haken(self, x, y, farbe=GRUEN, s=1.0):
        self.o.append(f"<polyline points='{x - 14 * s},{y} {x - 4 * s},{y + 11 * s} {x + 16 * s},{y - 13 * s}' fill='none' stroke='{farbe}' "
                      f"stroke-width='{6 * s}' stroke-linecap='round' stroke-linejoin='round'/>")

    def kreuz(self, x, y, farbe=ROT, s=1.0):
        for a, b in (((-12, -12), (12, 12)), ((-12, 12), (12, -12))):
            self.o.append(f"<line x1='{x + a[0] * s}' y1='{y + a[1] * s}' x2='{x + b[0] * s}' y2='{y + b[1] * s}' stroke='{farbe}' "
                          f"stroke-width='{6 * s}' stroke-linecap='round'/>")

    def legende(self, x, y, eintraege, abstand=230):
        """eintraege = [(farbe, 'Text') | ('schloss'|'stempel'|'muster'|'lupe'|'schluessel', farbe, 'Text'), …] – kleine Symbole mit Erklärung."""
        for i, e in enumerate(eintraege):
            typ, farbe, t = e if len(e) == 3 else ('schluessel', e[0], e[1])
            xi = x + i * abstand
            if typ == 'schloss':
                self.oeffentlich(xi + 14, y + 4, farbe, s=0.6); tx = xi + 34
            elif typ == 'stempel':
                self.stempel(xi + 14, y + 6, farbe, s=0.6); tx = xi + 34
            elif typ == 'muster':
                self.muster(xi + 12, y, farbe, s=0.55); tx = xi + 34
            elif typ == 'lupe':
                self.lupe(xi + 10, y - 2, farbe, s=0.6); tx = xi + 34
            else:
                self.schluessel(xi, y, farbe, s=0.7); tx = xi + 42
            self.text(tx, y + 5, t, 14, 'normal', '#333', 'start')

    # ---------------------------------------------------------------- Sequenzdiagramm
    def lebenslinien(self, xs, namen, y_oben, y_unten, farben=None, w=200, size=22):
        """Kopfkästen mit senkrechten gestrichelten Linien, z. B. Client und Server. xs = Mittelpunkte."""
        for i, (x, n) in enumerate(zip(xs, namen)):
            f = (farben or [BLAU] * len(xs))[i]
            self.box(x - w / 2, y_oben, w, 56, [n], f, size=size)
            self.linie([(x, y_oben + 56), (x, y_unten)], '#9aa5b1', 2, ende=False, gestrichelt=True)

    def nachricht(self, x1, x2, y, text, farbe='#333', gestrichelt=False, verloren=False, size=20):
        """waagerechter Pfeil zwischen zwei Lebenslinien mit Beschriftung darüber; verloren = Pfeil endet mit Kreuz in der Mitte."""
        if verloren:
            xm = (x1 + x2) / 2
            self.linie([(x1, y), (xm, y)], farbe, 3, ende=False, gestrichelt=gestrichelt)
            self.kreuz(xm, y, ROT, 0.9)
        else:
            self.linie([(x1, y), (x2, y)], farbe, 3, gestrichelt=gestrichelt)
        self.text((x1 + x2) / 2, y - 12, text, size, 'bold', farbe)

    def speichern(self, pfad):
        svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{self.w}' height='{self.h}' viewBox='0 0 {self.w} {self.h}'>" + ''.join(self.o) + "</svg>"
        fitz.open(stream=svg.encode('utf-8'), filetype='svg')[0].get_pixmap(alpha=False).save(pfad)
        return pfad
