"""One mission from start to landing: look, ask the AI, check its answer against the rules, fly it, repeat."""
import math, os, threading, time
import rules
from drone import PilotHasControl


class Stop(Exception):
    pass


class Flight:
    def __init__(self, drone, brain, config, folder, clock=1.0):
        self.d, self.b, self.c, self.L = drone, brain, config, config['limits']; self.folder = folder; self.clock = clock
        self.log = []; self.want = None; self.busy = False; self.picture = None; self.trail = []; self.started = 0.

    def say(self, t): self.log.append(t); print(time.strftime('%H:%M:%S'), t, flush=True)
    def now(self): return time.time() * self.clock

    def ready(self):
        """Why a mission can't start yet, or '' if it can"""
        d, s = self.d, self.d.s
        if not d.linked: return 'No link to the drone'
        if s['fix'] < 3 or s['sats'] < 10: return 'Waiting for GPS (%d satellites)' % s['sats']
        if s['battery'] < self.L['battery'] + 20: return 'Battery too low to start (%d%%)' % s['battery']
        if not s['armed']: return 'Arm the drone with your radio'
        if not d.in_ai_mode: return 'Flip your radio switch to AI mode'
        if math.hypot(*d.here[:2]) > self.L['radius'] or s['height'] > self.L['high']: return 'The drone is outside its limits, fly it closer first'
        return ''

    def start(self, mission):
        r = 'Already flying a mission' if self.busy else 'Write a mission first' if not mission.strip() else self.ready()
        if r: return r
        self.busy = True; self.want = None; self.log = []; self.trail = []; self.started = self.now()
        threading.Thread(target=self.run, args=(mission.strip()[:2000],), daemon=True).start(); return ''

    def tick(self):
        """Called many times a second in every wait. Checks everything that must end the mission, and keeps the watchdog fed."""
        s = self.d.s; self.d.feed()
        if not self.d.linked: raise Stop('lost the drone, it will come home by itself')
        if not self.d.in_ai_mode: raise PilotHasControl('control is with the pilot or the autopilot (%s)' % self.d.mode_name)
        if not s['armed']: raise Stop('the motors are off')
        if self.want in ('home', 'land', 'hold'): raise Stop(self.want)
        if s['battery'] < self.L['battery']: self.want = 'home'; self.say('Battery at %d%%, coming home' % s['battery'])
        elif self.now() - self.started > self.L['minutes'] * 60: self.want = 'home'; self.say('Time is up, coming home')
        p = (round(s['north'], 1), round(s['east'], 1), round(s['height'], 1))
        if not self.trail or math.dist(p, self.trail[-1]) > .5: self.trail = (self.trail + [p])[-2000:]
        time.sleep(.05 / self.clock)

    def until(self, test, seconds):
        t = self.now()
        while self.now() - t < seconds:
            self.tick()
            if test(): return True
        return False

    def aside(self, f, *a):
        """Runs something slow, like the AI, while the checks carry on"""
        box = {}
        def work():
            try: box['ok'] = f(*a)
            except Exception as e: box['bad'] = e
        t = threading.Thread(target=work, daemon=True); t.start()
        while t.is_alive(): self.tick()
        if 'bad' in box: raise box['bad']
        return box['ok']

    def look(self):
        try: self.picture = self.aside(self.b.photo)
        except (Stop, PilotHasControl): raise
        except Exception as e: self.picture = None; self.say('No picture: %s' % str(e)[:120])
        return self.picture

    def do(self, c):
        d, a = self.d, c['action']; self.say('%s %s - %s' % (a, ' '.join('%s %.0f' % (k, v) for k, v in c.items() if k not in ('action', 'why')), c['why']))
        if a in ('home', 'land'): raise Stop(a)
        if a == 'wait': self.until(lambda: False, c['seconds'])
        if a == 'photo':
            if not self.look(): return 'there was no picture to save'
            os.makedirs(self.folder, exist_ok=True); f = os.path.join(self.folder, time.strftime('%Y%m%d-%H%M%S') + '-%d.jpg' % len(self.log)); open(f, 'wb').write(self.picture); return 'photo saved'
        if a == 'go':
            g = (c['north'], c['east'], c['height']); far = math.dist(g, d.here); d.go_to(*g, heading=d.s['heading'])
            if not self.until(lambda: math.dist(g, d.here) < 1.2 and d.s['speed'] < .4, 15 + far * 2): d.go_to(*d.here); return 'did not arrive, so it stopped'
        if a == 'turn':
            d.go_to(*d.here, heading=c['heading'])
            if not self.until(lambda: abs((d.s['heading'] - c['heading'] + 180) % 360 - 180) < 6, 20): return 'the turn did not finish'
        return 'done'

    def run(self, mission):
        d = self.d; end = 'home'
        try:
            self.say('Mission: ' + mission)
            if d.s['height'] < 1.5 and d.s['landed'] != 2:
                self.say('Taking off to %d m' % self.L['takeoff']); d.take_off(self.L['takeoff'])
                if not self.until(lambda: d.s['height'] > self.L['takeoff'] - .7, 25): raise Stop('land')
            bad = 0
            for _ in range(self.L['moves']):
                pic = self.look(); s = d.s
                state = dict(north=round(s['north'], 1), east=round(s['east'], 1), height=round(s['height'], 1), heading=round(s['heading']), battery_percent=s['battery'], minutes_left=round(self.L['minutes'] - (self.now() - self.started) / 60, 1))
                try:
                    c = rules.check(self.aside(self.b.ask, mission, state, self.log, pic, self.L, self.c['keep_out']), d.here, self.L, self.c['keep_out'], s['heading'])
                    if not pic and c['action'] in ('go', 'photo'): raise rules.Refused('no picture this turn, so no new moves')
                    bad = 0
                except (Stop, PilotHasControl): raise
                except Exception as e:
                    bad += 1; self.say(('Refused: ' if isinstance(e, rules.Refused) else 'AI problem: ') + str(e)[:200])
                    if bad >= 3: self.say('Three bad answers in a row, coming home'); raise Stop('home')
                    self.until(lambda: False, 1); continue
                r = self.do(c)
                if r != 'done': self.say(r)
                self.until(lambda: False, 1)
            self.say('Used all its moves, coming home')
        except PilotHasControl as e: end = ''; self.say('Stopped: %s' % e)
        except Stop as e: end = str(e) if str(e) in ('home', 'land', 'hold') else ''; end or self.say('Stopped: %s' % e)
        except Exception as e: self.say('Program error, coming home: %r' % e)
        try:
            if end: self.finish(end)
        except PilotHasControl as e: self.say('Stopped: %s' % e)
        self.busy = False

    def finish(self, how):
        """Ask for home or landing until the autopilot confirms. If it never does, stop the heartbeat so its own failsafe brings it home."""
        if how == 'hold': self.d.go_to(*self.d.here); return self.say('Holding still. Start a new mission, or fly it with your radio')
        d = self.d; want = {'home': 6, 'land': 9}[how]; self.say({'home': 'Coming home to land', 'land': 'Landing here'}[how]); t = time.time()
        while time.time() - t < 6:
            d.feed()
            if d.s['mode'] == want: return
            if d.s['mode'] != 4: return self.say('Control is with the pilot')
            d.set_mode(want); time.sleep(.4)
        self.say('No answer. Going quiet so the drone comes home by itself. Take over with your radio if it does not')
        self.quiet = True

    quiet = False
