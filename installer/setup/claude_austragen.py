"""Deinstallation: entfernt den MCP-Server „kikursbauer“ wieder aus Claude – aber nur, wenn er auf diesen Programmordner
zeigt (ein Eintrag für ein Schul-Moodle bleibt unberührt).

    python claude_austragen.py <Programmordner>
"""
import json, os, sys

app = os.path.normcase(os.path.abspath(sys.argv[1]))
home = os.environ.get('KB_TEST_HOME') or os.path.expanduser('~')
appdata = os.path.join(home, 'AppData', 'Roaming') if os.environ.get('KB_TEST_HOME') else \
    os.environ.get('APPDATA', os.path.join(home, 'AppData', 'Roaming'))

for pfad in (os.path.join(home, '.claude.json'), os.path.join(appdata, 'Claude', 'claude_desktop_config.json')):
    try:
        with open(pfad, encoding='utf-8') as f:
            daten = json.load(f)
    except (OSError, ValueError):
        continue
    eintrag = daten.get('mcpServers', {}).get('kikursbauer')
    if not eintrag or not os.path.normcase(os.path.abspath(eintrag.get('command', ''))).startswith(app):
        continue
    del daten['mcpServers']['kikursbauer']
    with open(pfad + '.neu', 'w', encoding='utf-8') as f:
        json.dump(daten, f, indent=2, ensure_ascii=False)
    os.replace(pfad + '.neu', pfad)
    print('ausgetragen:', pfad)
