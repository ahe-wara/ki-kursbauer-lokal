"""MCP-Brücke für den Moodle-Webservice „KI-Kursbauer“ (Plugin local_kikursbauer) über das REST-Protokoll.

Braucht nur Python 3 (keine Zusatzpakete) und auf dem Moodle-Server kein MCP-Plugin.
Die Werkzeugliste kommt aus dem Plugin selbst (local_kikursbauer_get_tools) – nach Plugin-Updates ist hier nichts zu tun.

Einrichtung (einmal, Token unter Moodle › Profil › Einstellungen › Sicherheitsschlüssel, Dienst „KI-Kursbauer“):
    claude mcp add kikursbauer --scope user -e MOODLE_URL=https://moodle.example.de -e MOODLE_TOKEN=<token> -- python <pfad>/kikursbauer_mcp.py

Auch als Modul nutzbar:  from kikursbauer_mcp import rest_call
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

PROTOCOLS = ('2025-06-18', '2025-03-26', '2024-11-05')


class MoodleError(Exception):
    pass


def _flatten(prefix, value, out):
    """JSON-Argumente in die Formularschreibweise von Moodle-REST umwandeln: sections[0][name]=…"""
    if isinstance(value, dict):
        for key, sub in value.items():
            _flatten(f'{prefix}[{key}]' if prefix else str(key), sub, out)
    elif isinstance(value, (list, tuple)):
        for i, sub in enumerate(value):
            _flatten(f'{prefix}[{i}]', sub, out)
    elif value is None:
        return
    elif isinstance(value, bool):
        out.append((prefix, '1' if value else '0'))
    else:
        out.append((prefix, str(value)))


def rest_call(url, token, function, args=None, timeout=180):
    """Ruft eine Webservice-Funktion auf und gibt das Ergebnis zurück. Fehler von Moodle werden als MoodleError geworfen."""
    fields = [('wstoken', token), ('wsfunction', function), ('moodlewsrestformat', 'json')]
    _flatten('', args or {}, fields)
    body = urllib.parse.urlencode(fields).encode('utf-8')
    endpoint = url.rstrip('/') + '/webservice/rest/server.php'
    req = urllib.request.Request(endpoint, data=body, headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        raw = urllib.request.urlopen(req, timeout=timeout).read().decode('utf-8')
    except urllib.error.URLError as e:
        raise MoodleError(f'Moodle nicht erreichbar: {e}') from None
    raw = raw.replace(token, '***')
    try:
        data = json.loads(raw) if raw.strip() else None
    except ValueError:
        raise MoodleError('Antwort ist kein JSON: ' + raw[:500]) from None
    if isinstance(data, dict) and 'exception' in data:
        msg = data.get('message', '')
        if data.get('debuginfo'):
            msg += ' (' + data['debuginfo'] + ')'
        raise MoodleError(f"{data.get('errorcode', 'error')}: {msg}")
    return data


def _send(msg):
    sys.stdout.buffer.write((json.dumps(msg, ensure_ascii=False) + '\n').encode('utf-8'))
    sys.stdout.buffer.flush()


def main():
    url = os.environ.get('MOODLE_URL', '').strip()
    token = os.environ.get('MOODLE_TOKEN', '').strip()
    tools = None

    for line in sys.stdin.buffer:
        line = line.decode('utf-8').strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            continue
        method, rid = req.get('method'), req.get('id')
        if rid is None:
            continue  # Benachrichtigungen (z. B. notifications/initialized) brauchen keine Antwort.
        try:
            if method == 'initialize':
                asked = (req.get('params') or {}).get('protocolVersion')
                result = {
                    'protocolVersion': asked if asked in PROTOCOLS else PROTOCOLS[0],
                    'capabilities': {'tools': {}},
                    'serverInfo': {'name': 'kikursbauer', 'version': '1.0.0'},
                }
            elif method == 'ping':
                result = {}
            elif method == 'tools/list':
                if not url or not token:
                    raise MoodleError('MOODLE_URL und MOODLE_TOKEN sind nicht gesetzt.')
                if tools is None:
                    tools = json.loads(rest_call(url, token, 'local_kikursbauer_get_tools')['tools'])
                result = {'tools': tools}
            elif method == 'tools/call':
                params = req.get('params') or {}
                try:
                    data = rest_call(url, token, params.get('name', ''), params.get('arguments') or {})
                    result = {'content': [{'type': 'text', 'text': json.dumps(data, ensure_ascii=False)}]}
                except MoodleError as e:
                    result = {'content': [{'type': 'text', 'text': str(e)}], 'isError': True}
            else:
                _send({'jsonrpc': '2.0', 'id': rid, 'error': {'code': -32601, 'message': f'Unbekannte Methode {method}'}})
                continue
            _send({'jsonrpc': '2.0', 'id': rid, 'result': result})
        except Exception as e:  # noqa: BLE001 – Fehler an den Client melden statt abzustürzen
            _send({'jsonrpc': '2.0', 'id': rid, 'error': {'code': -32000, 'message': str(e)}})


if __name__ == '__main__':
    main()
