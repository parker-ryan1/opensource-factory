"""The control panel. Run on the Halo:  python quad/pilot/app.py   then open http://127.0.0.1:8090
Settings are in config.json. It only answers this computer, never the network."""
import json, os, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rules
from brain import Brain
from drone import Drone
from flight import Flight


def serve(flight, port=8090):
    d = flight.d; ok = {f'127.0.0.1:{port}', f'localhost:{port}'}

    class Page(BaseHTTPRequestHandler):
        def send(self, b, kind='application/json', code=200):
            self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.headers.get('Host') not in ok: return self.send(b'{}', code=403)
            p = self.path.split('?')[0]
            if p == '/': return self.send(open(os.path.join(HERE, 'panel.html'), 'rb').read(), 'text/html; charset=utf-8')
            if p == '/photo': return self.send(flight.picture, 'image/jpeg') if flight.picture else self.send(b'{}', code=404)
            if p == '/state':
                return self.send(json.dumps(dict(d.s, linked=d.linked, mode=d.mode_name, ai=d.in_ai_mode, busy=flight.busy, wait=flight.ready(), log=flight.log[-60:], trail=flight.trail[-600:], drone_says=d.said[-6:], limits=flight.L, keep_out=flight.c['keep_out'], picture=bool(flight.picture))).encode())
            self.send(b'{}', code=404)

        def do_POST(self):   # the extra header stops other web pages in the browser from pressing these buttons
            if self.headers.get('Host') not in ok or self.headers.get('X-Pilot') != 'yes': return self.send(b'{}', code=403)
            t = self.rfile.read(min(int(self.headers.get('Content-Length') or 0), 10000)).decode('utf8', 'replace'); r = ''
            if self.path == '/start': r = flight.start(t)
            elif self.path in ('/home', '/land', '/hold'):
                w = self.path[1:]
                if flight.busy: flight.want = w
                elif d.in_ai_mode: threading.Thread(target=flight.finish, args=(w,), daemon=True).start()
                else: r = 'Control is with the pilot. Use your radio'
            else: return self.send(b'{}', code=404)
            self.send(json.dumps({'problem': r}).encode())

        def log_message(self, *a): pass

    h = ThreadingHTTPServer(('127.0.0.1', port), Page); threading.Thread(target=h.serve_forever, daemon=True).start(); return h


def idle(flight):
    """Between missions this keeps the watchdog fed. In a mission the flight itself must do it, so a stuck mission still brings the drone home."""
    while True:
        if not flight.busy and not flight.quiet: flight.d.feed()
        time.sleep(.3)


if __name__ == '__main__':
    c = rules.load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'config.json'))
    d = Drone(c['drone'], c.get('key_file', '')); f = Flight(d, Brain(c['ai'], c['model'], c['camera']), c, os.path.join(HERE, 'photos')); serve(f); print('Open http://127.0.0.1:8090')
    try: idle(f)
    except KeyboardInterrupt: print('Stopped. If the drone is flying in AI mode it will come home in about 5 seconds.')
