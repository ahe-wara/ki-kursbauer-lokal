"""Rendert alle PDF-Seiten einer Einheit als Kontaktbogen (2 Seiten nebeneinander) nach <Einheit>/_vorschau/."""
import fitz, glob, os, sys
k = sys.argv[1]; out = os.path.join(k, '_vorschau'); os.makedirs(out, exist_ok=True)
for pdf in sorted(glob.glob(f'{k}/*.pdf')):
    d = fitz.open(pdf); name = os.path.basename(pdf)[:-4].split(' - ', 1)[1]
    for i in range(0, len(d), 2):
        pages = [d[j] for j in range(i, min(i + 2, len(d)))]
        pix = [p.get_pixmap(dpi=62) for p in pages]
        W = sum(p.width for p in pix) + 10; H = max(p.height for p in pix)
        sheet = fitz.open(); pg = sheet.new_page(width=W, height=H); x = 0
        for p in pix:
            pg.insert_image(fitz.Rect(x, 0, x + p.width, p.height), pixmap=p); pg.draw_rect(fitz.Rect(x, 0, x + p.width, p.height), color=(.6, .6, .6)); x += p.width + 10
        f = os.path.join(out, f'{name.replace(" ", "_")}_{i // 2 + 1}.png'); sheet[0].get_pixmap(dpi=144).save(f); print(f)
