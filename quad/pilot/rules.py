"""What the AI may ask for. Anything not listed here is refused, whatever the AI says. No part of this talks to the drone.
Distances are metres north and east of the take-off point, and height above it."""
import json, math

LIMITS = dict(radius=40, low=3, high=20, step=15, minutes=8, battery=30, moves=40, takeoff=5)
ACTIONS = {'go': ('north', 'east', 'height'), 'turn': ('heading',), 'photo': (), 'wait': ('seconds',), 'home': (), 'land': ()}
SCHEMA = {'type': 'object', 'properties': {'action': {'type': 'string', 'enum': list(ACTIONS)}, 'why': {'type': 'string'},
          **{k: {'type': 'number'} for k in ('north', 'east', 'height', 'heading', 'seconds')}}, 'required': ['action', 'why']}


class Refused(Exception):
    pass


def number(d, k):
    v = d.get(k)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise Refused(f'"{k}" must be a number')
    return float(v)


def read(text):
    """The AI's reply as a dict. Models often wrap JSON in other words, so take the first complete object."""
    i = text.rfind('</think>'); text = text[i + 8:] if i >= 0 else text
    i = text.find('{')
    if i < 0: raise Refused('no JSON in the reply')
    try: d = json.JSONDecoder().raw_decode(text[i:])[0]
    except ValueError: raise Refused('the JSON was broken')
    return d


def gap(a, b, p):
    """closest distance from point p to the straight line a-b"""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(a[0] + t * dx - p[0], a[1] + t * dy - p[1])


def check(d, here, limits=LIMITS, keep_out=(), heading=None):
    """Returns a clean command, or raises Refused with a reason the AI can read. here = (north, east, height)"""
    if not isinstance(d, dict) or d.get('action') not in ACTIONS: raise Refused('unknown action, use one of ' + ', '.join(ACTIONS))
    a = d['action']; c = {k: number(d, k) for k in ACTIONS[a]}; L = limits
    if a == 'go':
        n, e, h = c['north'], c['east'], c['height']
        if math.hypot(n, e) > L['radius']: raise Refused(f"that is {math.hypot(n, e):.0f} m from home, the limit is {L['radius']} m")
        if not L['low'] <= h <= L['high']: raise Refused(f"height must be {L['low']} to {L['high']} m")
        far = math.dist((n, e, h), here)
        if far > L['step']: raise Refused(f"that move is {far:.0f} m long, the limit is {L['step']} m, so use shorter moves")
        dn, de = n - here[0], e - here[1]; way = math.degrees(math.atan2(de, dn)) % 360
        if heading is not None and math.hypot(dn, de) > 2 and abs((way - heading + 180) % 360 - 180) > 30:   # there is no obstacle sensor, so the camera must have seen the way
            raise Refused(f'the camera must face the way first, turn to heading {way:.0f}')
        for k in keep_out:
            if gap(here[:2], (n, e), k[:2]) < k[2]: raise Refused(f'the path crosses the keep-out circle at north {k[0]}, east {k[1]}')
    if a == 'turn': c['heading'] %= 360
    if a == 'wait' and not 0 <= c['seconds'] <= 30: raise Refused('wait must be 0 to 30 seconds')
    return {'action': a, 'why': str(d.get('why', ''))[:300], **c}


def load(path):
    """Settings from config.json. The limits can be made tighter there, never looser than the autopilot's own fence."""
    c = json.load(open(path, encoding='utf8')); L = {**LIMITS, **c.get('limits', {})}; k = c.get('keep_out', [])
    if set(L) != set(LIMITS): raise SystemExit('config.json: unknown limit ' + ', '.join(set(L) - set(LIMITS)))
    top = dict(radius=50, high=25, step=25, minutes=12, moves=100)   # inside the 60 m, 30 m fence in copter.param
    for n, v in top.items():
        if not 0 < L[n] <= v: raise SystemExit(f'config.json: {n} must be above 0 and at most {v}')
    if not (2 <= L['low'] <= L['takeoff'] <= L['high'] and L['battery'] >= 25): raise SystemExit('config.json: need 2 <= low <= takeoff <= high, and battery at least 25')
    if any(len(x) != 3 or x[2] <= 0 for x in k): raise SystemExit('config.json: each keep_out is [north, east, radius]')
    c['limits'] = L; c['keep_out'] = k; return c
