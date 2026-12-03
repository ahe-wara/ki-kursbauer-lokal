"""MCP-Brücke des lokalen KI-Kursbauers: startet Moodle bei Bedarf und reicht dann an kikursbauer_mcp weiter."""
import os, socket, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kikursbauer_mcp  # noqa: E402


def laeuft(port):
    try:
        socket.create_connection(('127.0.0.1', port), 1).close()
        return True
    except OSError:
        return False


def main():
    port = int(os.environ.get('KB_PORT', '8642'))
    starter = os.environ.get('KB_STARTER', '')
    if not laeuft(port) and starter and os.path.exists(starter):
        flags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        try:
            # Aus dem Job von Claude lösen, damit Moodle nicht mit einer einzelnen Sitzung endet.
            subprocess.Popen([starter, '/hintergrund'], close_fds=True, creationflags=flags | 0x01000000)
        except OSError:
            subprocess.Popen([starter, '/hintergrund'], close_fds=True, creationflags=flags)
        ende = time.time() + 180
        while time.time() < ende and not laeuft(port):
            time.sleep(1)
    kikursbauer_mcp.main()


if __name__ == '__main__':
    main()
