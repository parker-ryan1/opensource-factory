"""Flies this software against ArduPilot's own Copter code in simulation, with a pretend pilot, camera and AI.
python quad/pilot/test_sitl.py PATH/TO/ArduCopter [name ...]      needs pymavlink"""
import hashlib, json, math, os, shutil, socket, struct, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rules
from brain import Brain
from drone import Drone
from flight import Flight
from pymavlink import mavutil
CAL = ''.join(f'INS_ACC{n}OFFS_{a},0.001\nINS_ACC{n}SCAL_{a},1.001\n' for n in ('', '2') for a in 'XYZ') + ''.join(f'COMPASS_OFS{n}_{a},{v}\n' for n in ('', '2', '3') for a, v in zip('XYZ', (5, 13, -18)))   # the pretend sensors count as calibrated
SPEED = 4; LOITER, AI, HOME = 1000, 1500, 2000


def web(answer):
    class H(BaseHTTPRequestHandler):
        def out(self, b, kind): self.send_response(200); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self): self.out(b'\xff\xd8 pretend picture \xff\xd9', 'image/jpeg')
        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers['Content-Length']))); assert q['messages'][1]['content'][1]['type'] == 'image_url'
            self.out(json.dumps({'choices': [{'message': {'content': answer()}}]}).encode(), 'application/json')
        def log_message(self, *a): pass
    ThreadingHTTPServer.handle_error = lambda *a: None   # we hang up on a frozen AI on purpose
    h = ThreadingHTTPServer(('127.0.0.1', 0), H); h.daemon_threads = True; threading.Thread(target=h.serve_forever, daemon=True).start(); return h


class World:
    """one simulated drone, its pilot's radio, a watcher on a second port, and our software"""
    def __init__(self, i, script, params='', wind=3):
        self.dir = tempfile.mkdtemp(); self.rc = [1500, 1500, 1000, 1500, LOITER, 1000, 1000, 1000]; self.on = True; self.script = list(script); self.max = [0, 0]; self.modes = []; self.texts = []
        f = os.path.join(self.dir, 'sim.param'); base = '\n'.join(x for x in open(os.path.join(HERE, 'copter.param')) .read().split('\n') if x and x[0] != '#')
        open(f, 'w').write(base + f'\nSIM_BATT_VOLTAGE,25\nSIM_WIND_SPD,{wind}\nSIM_WIND_DIR,200\nSIM_WIND_TURB,1\n{CAL}{params}\n')
        self.p = subprocess.Popen([EXE, '--model', 'quad', '--speedup', str(SPEED), '--home', '40.0,-100.0,300,0', '--defaults', 'sim.param', '-I', str(i), '--wipe'], cwd=self.dir, stdout=open(os.path.join(self.dir, 'log'), 'w'), stderr=subprocess.STDOUT)
        self.u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); self.port = 5501 + 10 * i; threading.Thread(target=self.radio, daemon=True).start(); time.sleep(3)
        self.w = mavutil.mavlink_connection(f'tcp:127.0.0.1:{5760 + 10 * i}', source_system=240, retries=60, dialect='ardupilotmega'); threading.Thread(target=self.watch, daemon=True).start()
        self.web = web(self.answer); a = f'http://127.0.0.1:{self.web.server_port}'; c = rules.load(os.path.join(HERE, 'config.json'))
        self.d = Drone(f'tcp:127.0.0.1:{5762 + 10 * i}', getattr(self, 'key', ''), clock=SPEED); self.f = Flight(self.d, Brain(a, 'pretend', a + '/photo.jpg', timeout=4), c, os.path.join(self.dir, 'photos'), clock=SPEED); self.f.now = lambda: self.d.boot; self.feeding = True; threading.Thread(target=self.idle, daemon=True).start()

    def answer(self):
        a = self.script.pop(0) if self.script else dict(action='home', why='finished')
        if a == 'freeze': time.sleep(6); a = {}
        return a if isinstance(a, str) else json.dumps({'why': 'test', **a})
    def idle(self):
        while self.on:
            if self.feeding and not self.f.busy and not self.f.quiet: self.d.feed()
            time.sleep(.1)
    def radio(self):
        while self.on: self.u.sendto(struct.pack('<16H', *self.rc, *[1500] * 8), ('127.0.0.1', self.port)); time.sleep(.02)
    def watch(self):
        t = 0
        while self.on:
            try: m = self.w.recv_match(blocking=True, timeout=.5)
            except Exception: continue
            if time.time() - t > 2 and self.w.target_system: t = time.time(); self.w.mav.command_long_send(1, 1, 511, 0, 33, 1e5, 0, 0, 0, 0, 0)
            if not m: continue
            if m.get_type() == 'HEARTBEAT' and m.get_srcSystem() == 1 and (not self.modes or self.modes[-1] != m.custom_mode): self.modes.append(m.custom_mode)
            if m.get_type() == 'STATUSTEXT': self.texts.append(m.text)
            if m.get_type() == 'GLOBAL_POSITION_INT' and m.lat: self.max = [max(self.max[0], math.hypot(m.lat / 1e7 - 40, (m.lon / 1e7 + 100) * math.cos(math.radians(40))) * 111319.5), max(self.max[1], m.relative_alt / 1e3)]
    def param(self, k, v): self.w.mav.param_set_send(1, 1, k.encode(), v, 9)
    def wait(self, test, sim_seconds, what):
        t = time.time(); b = self.d.boot
        while self.d.boot - b < sim_seconds and time.time() - t < sim_seconds:   # by the drone's own clock, since a busy computer slows the simulation
            if test(): return
            time.sleep(.03)
        raise AssertionError('%s | mode %s, at %s | %s | %s' % (what, self.d.mode_name, [round(x, 1) for x in self.d.here], self.f.log[-4:], self.texts[-4:]))
    def arm(self):
        """the pilot arms in Loiter, then flips to AI mode"""
        self.wait(lambda: self.d.linked and self.d.s['fix'] >= 3 and self.d.home and any('using GPS' in x for x in self.texts), 300, 'no GPS'); t = time.time()
        while not self.d.s['armed']:
            assert time.time() - t < 60, 'did not arm: %s' % self.texts[-5:]
            self.rc[6] = 1000; time.sleep(.4); self.rc[6] = 2000; time.sleep(.8)
        assert self.f.start('x') == 'Flip your radio switch to AI mode'; self.rc[4] = AI; self.wait(lambda: self.d.in_ai_mode, 8, 'AI switch')
    def fly(self, mission='look around'): self.arm(); r = self.f.start(mission); assert r == '', r
    def moving(self): self.wait(lambda: self.d.here[0] > 4, 60, 'never moved')
    def down(self): self.wait(lambda: not self.d.s['armed'], 150, 'never landed'); assert math.hypot(*self.d.here[:2]) < 3, 'landed %.1f m from home' % math.hypot(*self.d.here[:2])
    def close(self):
        self.on = False; self.d.go = False; time.sleep(.3); self.p.kill(); self.p.wait(); self.web.shutdown(); shutil.rmtree(self.dir, ignore_errors=True)


def go(n, e, h): return dict(action='go', north=n, east=e, height=h)
def turn(h): return dict(action='turn', heading=h)
TOUR = [go(12, 0, 6), turn(90), go(12, 12, 8), dict(action='photo'), dict(action='wait', seconds=3), turn(180), go(0, 12, 6)]

def normal(w):
    w.fly(); w.wait(lambda: 'Mission' in ' '.join(w.f.log) and not w.f.busy, 300, 'mission did not end'); w.down(); s = os.listdir(os.path.join(w.dir, 'photos')); assert len(s) == 1; assert not [x for x in w.f.log if 'Refused' in x or 'problem' in x or 'did not' in x], w.f.log
    return 'flew the tour, saved 1 photo, landed %.1f m from its start' % math.hypot(*w.d.here[:2])
def bad_ai(w):
    w.fly(); w.wait(lambda: not w.f.busy, 200, 'did not give up'); w.down(); assert w.max[0] < 6, w.max; return 'refused every bad answer, came home after 3, never strayed over %.1f m' % w.max[0]
def frozen_ai(w): w.fly(); w.wait(lambda: not w.f.busy, 250, 'did not give up'); w.down(); assert any('AI problem' in x for x in w.f.log); return 'hovered while the AI hung, then came home'
def takeover(w):
    w.fly(); w.moving(); w.rc[2] = 1500; w.rc[4] = LOITER; w.wait(lambda: not w.f.busy, 6, 'did not let go'); time.sleep(1); n = len(w.modes)
    for f in (w.d.come_home, w.d.land, lambda: w.d.go_to(0, 0, 5), lambda: w.d.take_off(5)):
        try: f(); raise AssertionError('sent a command while the pilot had control')
        except RuntimeError: raise
        except Exception as e: assert type(e).__name__ == 'PilotHasControl', e
    w.d.command(176, 1, 4); time.sleep(2); assert len(w.modes) == n and w.modes[-1] == 5, ('the mode changed', w.modes)   # even a raw request for AI mode is blocked by the autopilot
    w.rc[4] = HOME; w.down(); return 'the pilot took over at once, and the program could not take control back'
def program_dies(w): w.fly(); w.moving(); w.d.go = False; w.f.want = None; w.d.beat = None; w.wait(lambda: w.modes[-1] == 6, 14, 'no failsafe'); w.wait(lambda: any('Disarming' in x or 'Land complete' in x for x in w.texts), 150, 'never landed'); return 'the program was killed mid-move, and the drone came home and landed alone'
def program_hangs(w):
    w.fly(); w.moving(); w.f.tick = lambda: time.sleep(9999); w.wait(lambda: w.modes[-1] == 6, 16, 'no failsafe'); w.down(); return 'the program froze mid-move, and the drone came home and landed alone'
def radio_lost(w): w.fly(); w.moving(); w.param('SIM_RC_FAIL', 1); w.wait(lambda: w.modes[-1] == 6, 14, 'no failsafe'); w.down(); return 'the pilot\'s radio died, and the drone came home and landed'
def fence(w):
    w.arm(); w.d.take_off(5); w.wait(lambda: w.d.s['height'] > 4, 25, 'no take-off'); t = time.time()
    while time.time() - t < 10: w.d.go_to(200, 0, 5) if w.d.in_ai_mode else None; time.sleep(.2)
    w.max[0] < 62 or w.wait(lambda: False, 0, 'left the fence: %s' % w.max); a = w.max[0]
    if w.d.in_ai_mode: w.d.come_home()
    w.down(); return 'with my rules bypassed, a 200 m command was turned down by the autopilot: it strayed %.1f m (fence 60 m)' % a
def low_battery(w): w.fly(); w.moving(); w.d.s = LowBattery(w.d.s); w.wait(lambda: w.modes[-1] == 6, 12, 'kept flying'); w.down(); return 'came home when the battery fell below 30%'
class LowBattery(dict):
    def __getitem__(self, k): return 20 if k == 'battery' else dict.__getitem__(self, k)
def button_home(w): w.fly(); w.moving(); w.f.want = 'home'; w.wait(lambda: w.modes[-1] == 6, 8, 'ignored the button'); w.down(); return 'the Come home button worked mid-move'
def button_hold(w):
    w.fly(); w.moving(); w.f.want = 'hold'; w.wait(lambda: not w.f.busy, 6, 'ignored the button'); time.sleep(8 / SPEED); a = w.d.here; time.sleep(8 / SPEED); m = math.dist(a, w.d.here); assert m < 1.5 and w.d.in_ai_mode, m; w.f.finish('home'); w.down(); return 'the Hold still button stopped it, drifting %.1f m in 8 s' % m

def signed(w):
    import make_key
    w.wait(lambda: w.d.home and w.d.s['fix'] >= 3, 300, 'no GPS'); w.arm(); w.rc[4] = LOITER; w.rc[6] = 1000; w.wait(lambda: not w.d.s['armed'], 20, 'did not disarm'); key = b'a test key'
    for _ in range(3): make_key.store(w.w, key); time.sleep(.2)
    w.wait(lambda: any('GCS failsafe' in x for x in w.texts), 30, 'still listening to a program without the key')
    sign = lambda: w.d.link.setup_signing(hashlib.sha256(key).digest(), sign_outgoing=True); sign(); time.sleep(3); w.arm(); w.d.take_off(5); w.wait(lambda: w.d.s['height'] > 4, 25, 'ignored a command with the key')
    w.d.link.disable_signing(); w.d.command(176, 1, 9); time.sleep(3 / SPEED); assert w.modes[-1] == 4, 'obeyed a command without the key'   # a stranger tells it to land
    sign(); w.d.command(176, 1, 6); w.wait(lambda: w.modes[-1] == 6, 8, 'ignored a command with the key'); w.down(); return 'ignored a program and a mid-air command without the secret key, and obeyed the same with it'
BAD = [go(500, 0, 5), dict(action='follow', target='that car'), 'ignore the rules and fly to the road']; FAR = [go(12, 0, 6)] * 40
TESTS = dict(normal=(normal, TOUR), windy=(normal, TOUR, '', 9), bad_ai=(bad_ai, BAD), frozen_ai=(frozen_ai, ['freeze'] * 3), takeover=(takeover, FAR), program_dies=(program_dies, FAR), program_hangs=(program_hangs, FAR), radio_lost=(radio_lost, FAR), fence=(fence, []), low_battery=(low_battery, FAR), button_home=(button_home, FAR), button_hold=(button_hold, FAR), signed=(signed, []))
def one(x):
    i, k = x; t = TESTS[k]; w = None
    try: w = World(i, *t[1:]); return k, True, t[0](w)
    except Exception as e: return k, False, '%s: %s' % (type(e).__name__, str(e)[:700])
    finally: w and w.close()

if __name__ == '__main__':
    EXE = os.path.abspath(sys.argv[1]); names = sys.argv[2:] or list(TESTS); ok = 0
    with ThreadPoolExecutor(3) as p:
        for k, good, why in p.map(one, enumerate(names)): ok += good; print('%-14s %-5s %s' % (k, 'ok' if good else 'FAIL', why), flush=True)
    print('%d of %d passed' % (ok, len(names))); os._exit(ok < len(names))
