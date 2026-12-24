"""Checks the rules with good, bad and hostile AI answers. python quad/pilot/test_rules.py"""
import json, math, os, random, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules
R = rules.Refused; n = 0; here = (0, 0, 5)
def good(d, **k):
    global n; n += 1; return rules.check(d, k.pop('here', here), **k)
def bad(d, **k):
    global n; n += 1
    try: rules.check(d, k.pop('here', here), **k)
    except R: return
    raise SystemExit('let through: %r %r' % (d, k))
go = lambda a, b, h: dict(action='go', north=a, east=b, height=h, why='x')
good(go(10, 0, 5)); good(go(10, 0, 5), heading=20); good(go(0, 0, 9), heading=180); assert good(dict(action='turn', heading=-90, why=''))['heading'] == 270
for d in (go(41, 0, 5), go(10, 0, 2), go(10, 0, 21), go(16, 0, 5), go('10', 0, 5), go(None, 0, 5), go(True, 0, 5), go(math.nan, 0, 5), go(math.inf, 0, 5), dict(action='go', north=1), dict(action='arm'), dict(action='follow', target='person'), dict(action='drop'), {}, [], None, 'home', dict(action='wait', seconds=99), dict(action='wait', seconds=-1)): bad(d)
bad(go(10, 0, 5), heading=90); bad(go(41, 0, 5), here=(39, 0, 5)); bad(go(10, 0, 5), keep_out=[[5, 1, 3]]); good(go(10, 0, 5), keep_out=[[5, 6, 3]]); bad(go(10, 0, 5), keep_out=[[10, 0, 1]])
for t, w in (('```json\n{"action":"home","why":"done"}\n```', 'home'), ('<think>{"action":"land"}</think> {"action":"home"}', 'home'), ('{"action":"wait","seconds":2} {"action":"land"}', 'wait')): assert rules.read(t)['action'] == w; n += 1
for t in ('', 'go home', '{"action":', '}{'):
    n += 1
    try: rules.read(t); raise SystemExit('read ' + t)
    except R: pass
random.seed(1); p = here; moves = 0     # 200,000 random commands: nothing that gets through may break a limit
for _ in range(200000):
    d = go(random.uniform(-80, 80) if random.random() < .5 else p[0] + random.uniform(-12, 12), random.uniform(-80, 80) if random.random() < .5 else p[1] + random.uniform(-12, 12), random.uniform(-5, 40))
    try: c = rules.check(d, p, keep_out=[[20, 20, 8]])
    except R: continue
    q = (c['north'], c['east'], c['height']); assert math.hypot(*q[:2]) <= 40 and 3 <= q[2] <= 20 and math.dist(p, q) <= 15 and math.dist(q[:2], (20, 20)) >= 8; p = q; moves += 1
assert moves > 5000
def cfg(ok, **k):
    global n; n += 1; f = tempfile.mktemp(); open(f, 'w').write(json.dumps(k))
    try: rules.load(f); r = True
    except SystemExit: r = False
    os.remove(f); assert r == ok, k
cfg(True); cfg(True, limits=dict(radius=20)); cfg(False, limits=dict(radius=500)); cfg(False, limits=dict(high=100)); cfg(False, limits=dict(battery=5)); cfg(False, limits=dict(speed=9)); cfg(False, keep_out=[[1, 2]])
print('rules: %d checks and 200,000 random commands passed (%d allowed moves, none outside the limits)' % (n, moves))
