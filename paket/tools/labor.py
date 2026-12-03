"""Interaktive Labore (JavaScript) als eigene Moodle-Seite – Gerüst, Vollbild-Knopf, Hinweis fürs Tiles-Popup, Knopf im Arbeitsauftrag.

Konventionen eines Labors (damit die Bausteine hier passen):
- Alles steckt in <div id="@U@"> … </div>; @U@ wird durch eine eindeutige id ersetzt (mehrere Labore pro Seite möglich).
- Elemente werden über data-r="name" angesprochen, im Skript mit $('name'); R ist das Wurzel-Element.
- Der eigentliche Inhalt liegt in <div data-r="app" style="display:none">; läuft das Skript, blendet NOJSJS ihn ein und entfernt
  den Hinweis aus nojs(). Im Kachel-Popup von format_tiles läuft kein JavaScript – dann sieht man nur den Hinweis mit Knopf.
- Seite nie im Moodle-Editor speichern (das Skript kann verloren gehen), nur per Bau-Skript.

Beispiel:
    html = geruest('ohm', 'Ohmsches Gesetz', '<input data-r="u" type="range" min="0" max="12"> <span data-r="i"></span>',
                   js="$('u').oninput=function(){$('i').textContent=(this.value/100).toFixed(2)+' A';};")
    cm = labor_seite(section, 'A3', '🔬 Labor: Ohmsches Gesetz', html, aa_cmid)
    # danach im Arbeitsauftrag: mit_labor(aa_html, 'Labor') und '@@LABOR@@' durch cm ersetzen
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mb import add, call, update  # noqa: E402

CSS = """#@U@.voll,#@U@:fullscreen{max-width:none;width:100%;height:100%;overflow:auto;background:#fff;padding:14px 18px;box-sizing:border-box}
#@U@:-webkit-full-screen{max-width:none;width:100%;height:100%;overflow:auto;background:#fff;padding:14px 18px;box-sizing:border-box}
#@U@.voll{position:fixed;inset:0;z-index:100000}
#@U@ .vollk{margin-left:auto}"""

KNOPF = '<button class="vollk" data-r="voll" title="Labor auf dem ganzen Bildschirm zeigen (Esc beendet)">⛶ Vollbild</button>'

JS = """(function(){var d=document,b=$('voll');
 function an(){return d.fullscreenElement===R||d.webkitFullscreenElement===R||R.classList.contains('voll');}
 function knopfV(){b.textContent=an()?'✕ Vollbild beenden':'⛶ Vollbild';}
 function ersatz(){R.classList.add('voll');knopfV();}
 b.onclick=function(){
  if(d.fullscreenElement||d.webkitFullscreenElement){(d.exitFullscreen||d.webkitExitFullscreen).call(d);return;}
  if(R.classList.contains('voll')){R.classList.remove('voll');knopfV();return;}
  var f=R.requestFullscreen||R.webkitRequestFullscreen;
  if(!f){ersatz();return;}
  try{var p=f.call(R);if(p&&p.catch)p.catch(ersatz);}catch(e){ersatz();}};
 d.addEventListener('fullscreenchange',knopfV);d.addEventListener('webkitfullscreenchange',knopfV);
 d.addEventListener('keydown',function(e){if(e.key==='Escape'&&R.classList.contains('voll')){R.classList.remove('voll');knopfV();}});})();"""


def nojs(link=None):
    """Hinweis, der nur sichtbar bleibt, wenn kein JavaScript läuft (z. B. im Kachel-Popup von format_tiles)."""
    knopf = (f"<p style='margin:8px 0 0'><a href='{link}' target='_blank' class='btn btn-primary'>🔬 Labor in eigenem Tab öffnen</a></p>"
             if link else "<p style='margin:6px 0 0'>Öffnen Sie die Seite in einem eigenen Tab: Rechtsklick auf den Namen → „Link in neuem Tab öffnen“.</p>")
    return ("<div data-r='nojs' style='border-left:5px solid #c0392b;background:#fdecea;border-radius:8px;padding:12px 16px;margin:8px 0'>"
            "⚠️ <b>Das Labor startet in diesem Fenster nicht.</b> Es braucht JavaScript, und das Kachel-Fenster führt es nicht aus." + knopf + "</div>")


NOJSJS = "(function(){var n=$('nojs');if(n)n.parentNode.removeChild(n);$('app').style.display='';})();"
# Fehler aus Skripten dieser Seite als rote Zeile über dem Labor anzeigen – einmal je Labor
NOJSJS += ("(function(){var gezeigt=false;window.addEventListener('error',function(ev){if(gezeigt||(ev.filename&&ev.filename!==location.href))return;"
           "gezeigt=true;var d=document.createElement('div');d.style.cssText='border-left:5px solid #c0392b;background:#fdecea;border-radius:8px;"
           "padding:8px 12px;margin:6px 0;font-size:.9em';d.textContent='⚠️ Fehler im Labor: '+ev.message+' (Zeile '+ev.lineno+') – bitte der Lehrkraft melden.';"
           "R.insertBefore(d,R.firstChild);});})();")


def geruest(uid, titel, inhalt, css='', js='', link=None):
    """Fertiges Labor-HTML: Kopfzeile mit Titel und Vollbild-Knopf, Inhalt, eigenes CSS (mit #@U@ als Präfix) und JS."""
    h = (f'<div id="@U@" style="font-family:system-ui,sans-serif;max-width:1180px;margin:0 auto">'
         f'<style>{CSS}\n{css}</style>{nojs(link)}'
         f'<div data-r="app" style="display:none"><div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">'
         f'<b style="font-size:1.1em">{titel}</b>{KNOPF}</div>{inhalt}</div>'
         "<script>(function(){var U='@U@',R=document.getElementById(U),$=function(r){return R.querySelector('[data-r=\"'+r+'\"]');};"
         f"{NOJSJS}{JS}{js}}})();</script></div>")
    return h.replace('@U@', uid)


def labor_knopf(was):
    """Knopf für den Arbeitsauftrag; @@LABOR@@ danach durch die cmid der Labor-Seite ersetzen."""
    return (f"<p><a class='btn btn-danger' href='/mod/page/view.php?id=@@LABOR@@' target='_blank'>🔬 {was} in neuem Tab öffnen</a> "
            "<span class='text-muted' style='font-size:.85rem'>– so haben Sie Aufgaben und Labor nebeneinander.</span></p>")


def mit_labor(aa_html, was):
    """Knopf direkt unter den Material-Kasten des Arbeitsauftrags setzen."""
    return aa_html.replace('</p></div>', '</p></div>' + labor_knopf(was), 1)


def labor_seite(section, k, name, html_, vor_cmid):
    """Legt die Labor-Seite an (oder aktualisiert sie), schiebt sie vor vor_cmid (meist den Arbeitsauftrag) und gibt die cmid zurück."""
    fuss = (f"<p class='text-muted' style='font-size:.85rem'>Die Aufgaben dazu stehen im <b>Arbeitsauftrag {k}</b>.</p>")
    cm = add(section, 'page', name, '<p>Interaktives Modell zum Ausprobieren – die Aufgaben stehen im Arbeitsauftrag.</p>',
             {'content': html_ + fuss})
    update(cm, settings={'content': html_ + fuss})
    call('local_kikursbauer_move_module', {'cmid': cm, 'section': section, 'beforecmid': vor_cmid})
    return cm
