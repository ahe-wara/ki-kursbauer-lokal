"""Rendert die Folien einer Einheit (folien.html, vom Bau-Skript über infobuch() erzeugt) als PNG-Bilder für das Infoblatt.

Aufruf: python folien_bilder.py KURS/A1   →  arbeitsblaetter/KURS/A1/bilder/folien/folie_01.png …
Chrome headless druckt folien.html (eine Folie pro Seite, A4 quer), PyMuPDF schneidet jede Seite auf den Inhalt zu.
"""
import os, pathlib, subprocess, sys
import fitz
import numpy as np

# Chrome oder Edge (Edge ist auf jedem Windows 10/11 vorhanden); eigener Pfad über KB_BROWSER
_KANDIDATEN = (os.environ.get('KB_BROWSER'), r'C:\Program Files\Google\Chrome\Application\chrome.exe',
               os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe'),
               r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Microsoft\Edge\Application\msedge.exe')
CHROME = next((p for p in _KANDIDATEN if p and os.path.isfile(p)), None)
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(unit):
    if not CHROME:
        sys.exit('Weder Chrome noch Edge gefunden – Pfad in KB_BROWSER setzen.')
    d = os.path.join(BASE, unit)
    html = os.path.join(d, 'folien.html')
    pdf = os.path.join(d, 'bilder', 'folien.pdf')
    out = os.path.join(d, 'bilder', 'folien')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--allow-file-access-from-files', '--no-pdf-header-footer',
                    '--virtual-time-budget=8000', f'--print-to-pdf={pdf}', pathlib.Path(html).as_uri()],
                   check=True, capture_output=True, timeout=120)
    doc = fitz.open(pdf)
    n = 0
    for page in doc:
        pix = page.get_pixmap(dpi=220, alpha=False)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        inhalt = np.where((img < 245).any(axis=2))          # alles, was nicht (fast) weiß ist
        if not len(inhalt[0]):
            continue
        y0, y1, x0, x1 = inhalt[0].min(), inhalt[0].max(), inhalt[1].min(), inhalt[1].max()
        rand = 6
        clip = fitz.IRect(max(0, x0 - rand), max(0, y0 - rand), min(pix.width, x1 + rand), min(pix.height, y1 + rand))
        n += 1
        fitz.Pixmap(pix, 0).save if False else None
        teil = fitz.Pixmap(fitz.csRGB, clip, False)
        teil.copy(pix, clip)
        teil.set_origin(0, 0)
        teil.save(os.path.join(out, f'folie_{n:02d}.png'))
    doc.close()
    os.remove(pdf)
    print(f'{unit}: {n} Folien als Bild')


if __name__ == '__main__':
    for u in sys.argv[1:]:
        main(u)
