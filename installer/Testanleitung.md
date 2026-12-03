# Test des Installers

Ziel: prüfen, ob `KI-Kursbauer-Lokal-Setup-<Version>.exe` auf einem Rechner läuft, auf dem noch nichts von KI-Kursbauer Lokal liegt –
möglichst so, wie es eine Kollegin erlebt.

## Vorbereitung
1. Setup-Datei auf den Testrechner bringen (USB-Stick oder Netzlaufwerk; ca. 150 MB):
   `installer\_bau\ausgabe\KI-Kursbauer-Lokal-Setup-<Version>.exe`
2. **Empfohlen:** auf dem Testrechner ein neues **Standardkonto ohne Adminrechte** mit Umlaut und Leerzeichen im Namen
   anlegen, z. B. „Jürgen Test“ (Einstellungen › Konten › Andere Benutzer). Damit prüfen wir drei offene Punkte auf einmal:
   keine Adminrechte, Umlaut im Pfad, Leerzeichen im Pfad. Mit diesem Konto anmelden.
3. In diesem Konto die Claude-Desktop-App installieren und anmelden (wie eine Kollegin es tun müsste).

## Test (bitte notieren, was passiert)
| Nr. | Schritt | Erwartet |
|---|---|---|
| 1 | Setup doppelklicken | evtl. SmartScreen-Warnung → „Weitere Informationen“ → „Trotzdem ausführen“. Keine Frage nach Adminrechten. |
| 2 | Weiter → Fertig („KI-Kursbauer Lokal jetzt starten“ angehakt lassen) | Installation ca. 1–2 min |
| 3 | Fenster „KI-Kursbauer Lokal“ | „Erster Start: Moodle wird eingerichtet …“, nach ca. 15–60 s „Moodle läuft“ |
| 4 | Browser | Moodle öffnet sich **angemeldet** bei „Meine Kurse“, deutsche Oberfläche |
| 5 | Evtl. Firewall-Abfrage | sollte **nicht** kommen (Moodle hört nur auf 127.0.0.1) – falls doch: Screenshot |
| 6 | Explorer › Dokumente › KI-Kursbauer | Ordner mit CLAUDE.md, tools, `.claude\skills` (versteckter Ordner) |
| 7 | Claude-App neu starten › Code › Ordner „Dokumente\KI-Kursbauer“ öffnen › „Liste die Kursbereiche in Moodle auf.“ | Claude nennt „Meine Kurse“ |
| 8 | Im Startfenster „Beispiel kopieren“, in Claude einfügen und abschicken | Kurs „Elektrische Ladung“ erscheint in Moodle (Knopf „Moodle öffnen“), Kacheln mit Bild, Info als Folienbuch, PDF-Knöpfe im Arbeitsauftrag (Word nötig) |
| 9 | Fenster „KI-Kursbauer Lokal“ schließen → „Ja“ | Fenster zu, Moodle nicht mehr erreichbar |
| 10 | Nur Claude öffnen (ohne Desktop-Symbol), wieder nach den Kursbereichen fragen | Claude startet Moodle selbst (kleines Fenster erscheint minimiert) |
| 11 | Rechner neu starten, Desktop-Symbol | Moodle startet ohne Ersteinrichtung, der Testkurs ist noch da |
| 12 | Einstellungen › Apps › „KI-Kursbauer Lokal“ deinstallieren | Programm weg; in Claude ist der Server „kikursbauer“ verschwunden |

**Update:** neue Setup-Datei einfach über die alte installieren. Beim nächsten Start frischt der Starter
Skills und Werkzeuge im Arbeitsordner auf; Kurse und eigene Notizen in der CLAUDE.md bleiben. Danach Claude neu starten.

## Wenn etwas schiefgeht
Den Ordner mit den Protokollen schicken: `%LOCALAPPDATA%\KI-Kursbauer\daten\logs`
(in die Adresszeile des Explorers tippen). **Nicht** mitschicken: `zugang.php` und `token.txt` im Ordner darüber – das sind Passwörter.
Dazu: Windows-Version, Konto mit oder ohne Adminrechte, Screenshot der Fehlermeldung.

Nach dem Test darf der Ordner `%LOCALAPPDATA%\KI-Kursbauer` gelöscht werden (dort liegen die Testkurse; die Deinstallation lässt
ihn absichtlich stehen).
