"""Moves each joint alone through its whole range, then tries some whole-body poses, looking for solids that overlap.
FreeCAD's python.exe test_motion.py EXPORT I/N      (runs share I of N, so that shares can run side by side)
FreeCAD's python.exe test_motion.py EXPORT merge    (joins the shares into results/motion.json)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
STEP = 5.   # degrees, at most


def P(leg={}, arm={}, legs=None, **other):
    """legs = (left, right) gives each leg its own angles. Keys: hip_pitch, hip_roll, knee, ankle_pitch, shoulder_pitch, shoulder_roll, elbow ..."""
    q = dict(other)
    for i, s in enumerate('lr'):
        for g, limb in ((legs[i] if legs else leg, 'leg_'), (arm, 'arm_')):
            for k, v in g.items(): q[f'{k}_{s}' if k in ('hip_pitch', 'shoulder_pitch') else f'{limb}{s}.{k}'] = v
    return q
POSES = {
 'deep squat, knees 100': P(dict(hip_pitch=72, knee=100, ankle_pitch=-28), dict(shoulder_pitch=70, elbow=20)),
 'half squat, knees 60': P(dict(hip_pitch=34, knee=60, ankle_pitch=-26), dict(shoulder_pitch=45, elbow=30)),
 'step': P(arm=dict(shoulder_pitch=10), legs=(dict(hip_pitch=35, knee=40, ankle_pitch=-5), dict(hip_pitch=-20, knee=5, ankle_pitch=-25, toe_bend=-20))),
 'long step up': P(arm=dict(shoulder_pitch=10), legs=(dict(hip_pitch=80, knee=95, ankle_pitch=-15), dict(hip_pitch=0, knee=10, ankle_pitch=-10))),
 'reach forward': P(arm=dict(shoulder_pitch=90, elbow=0), waist_bend=15),
 "the design's own reach pose": P(arm=dict(shoulder_pitch=60, elbow=40)),
 'reach down, bent hips and knees': P(dict(hip_pitch=80, knee=70, ankle_pitch=10), dict(shoulder_pitch=60, elbow=5), waist_bend=30),
 'arms up': P(arm=dict(shoulder_pitch=150, shoulder_roll=-15, elbow=0)),
 'arms out sideways': P(arm=dict(shoulder_roll=-90)),
 'carry a tote': P(arm=dict(shoulder_pitch=15, shoulder_roll=-10, elbow=85)),
 'twist and look': P(arm=dict(shoulder_pitch=20, elbow=30), waist_turn=60, neck_turn=70, head_nod=25),
 'side step, arms held out': P(arm=dict(shoulder_roll=-45), legs=(dict(hip_roll=-12, ankle_roll=12), dict(hip_roll=-12, ankle_roll=12))),
}


def hits(c, d, T, rest, names):
    """Overlaps in pose T among pairs whose relative position differs from the default pose."""
    out = []
    inv = {n: np.linalg.inv(T[n]) for n in names}; inv0 = {n: np.linalg.inv(rest[n]) for n in names}
    for a, b in c.pairs(T, names):
        if np.abs(inv[a] @ T[b] - inv0[a] @ rest[b]).max() < 1e-7: continue
        c.tested += 1; v = c.shared(T, a, b)
        if v > .05 or v != v: out.append([a, b, round(v, 2)])
    return sorted(out, key=lambda x: -x[2])


def main(folder, share):
    from clash import Clash
    import time
    i, n = map(int, share.split('/')); d = Design(folder); c = Clash(d); c.tested = 0; rest = d.poses(); names = list(d.U); os.makedirs(folder + '/motion', exist_ok=True)
    jobs = [('joint', j) for j in d.rest] + [('pose', p) for p in POSES]
    for kind, j in jobs[i::n]:
        f = f'{folder}/motion/' + re.sub(r'\W+', '_', f'{kind}_{j}') + '.json'
        if os.path.exists(f): continue
        t = time.time(); c.cache.clear(); c.tested = 0; e = len(c.errors)
        if kind == 'pose':
            q = POSES[j]; bad = [k for k, v in q.items() if not d.joint[k]['limit'][0] <= v <= d.joint[k]['limit'][1]]
            T = d.poses(q); r = dict(pose=j, angles=q, outside_limits=bad, overlaps=hits(c, d, T, rest, names),
                sole_tilt_deg={s: round(float(np.degrees(np.arccos(np.clip(T[f'leg_{s}.foot'][2, 2], -1, 1)))), 2) for s in 'lr'},
                forward_mm={k: round(-float(M[1, 3]), 1) for k, M in (('left knee', T['leg_l.shin_out'] @ d.U['leg_l.shin_out']['F']['knee']), ('left palm', T['arm_l.hand.palm'] @ d.U['arm_l.hand.palm']['F']['bend']))})
        else:
            lo, hi = d.joint[j]['limit']; a = np.linspace(lo, hi, int(np.ceil((hi - lo) / STEP)) + 1); r = dict(joint=j, limit=[lo, hi], steps=len(a), at={})
            for x in a:
                o = hits(c, d, d.poses({j: x}), rest, names)
                if o: r['at'][round(float(x), 2)] = o
            bad = [float(k) for k in r['at']]; at = d.rest[j]
            r['clear'] = [max([a[np.nonzero(a > b)[0][0]] for b in bad if b < at and b < hi], default=lo), min([a[np.nonzero(a < b)[0][-1]] for b in bad if b >= at and b > lo], default=hi)]
            if kind == 'joint' and bad:   # find where the overlap starts, to 0.25 degrees
                for side, worst in ((0, [b for b in bad if b < at]), (1, [b for b in bad if b >= at])):
                    if not worst or r['clear'][side] in (lo, hi)[side:side + 1]: continue
                    good, no = float(r['clear'][side]), max(worst) if side == 0 else min(worst)
                    while abs(no - good) > .25:
                        m = (good + no) / 2
                        if hits(c, d, d.poses({j: m}), rest, names): no = m
                        else: good = m
                    r['clear'][side] = good
        r.update(pairs_tested=c.tested, errors=c.errors[e:], seconds=round(time.time() - t))
        json.dump(r, open(f, 'w'), indent=1, default=lambda x: x.item()); print(kind, j, r.get('clear', ''), [o[:3] for o in r.get('overlaps', [])][:6], len(r.get('at', [])), 'bad steps', r['seconds'], 's', flush=True)


def merge(folder):
    from glob import glob
    R = [json.load(open(f)) for f in sorted(glob(folder + '/motion/*.json'))]; J = [r for r in R if 'joint' in r]; O = [r for r in R if 'pose' in r]
    for r in J:   # one line per pair: worst volume and the angles where it happens
        p = {}
        for x, l in r.pop('at').items():
            for a, b, v in l: q = p.setdefault((a, b), dict(a=a, b=b, worst_mm3=0, angles=[])); q['angles'].append(float(x)); q['worst_mm3'] = max(v, q['worst_mm3'])
        r['pairs'] = sorted(p.values(), key=lambda q: -q['worst_mm3']); r['pass'] = not p and not r['errors']
        for q in r['pairs']: q['angles'] = [min(q['angles']), max(q['angles'])]
    for r in O: r['pass'] = not r['overlaps'] and not r['errors'] and not r['outside_limits']
    s = dict(joints=len(J), joints_clear=sum(r['pass'] for r in J), joint_positions=sum(r['steps'] for r in J), pairs_tested=sum(r['pairs_tested'] for r in R), pairs_that_can_overlap=len({(q['a'], q['b']) for r in J for q in r['pairs']}),
             poses=len(O), poses_clear=sum(r['pass'] for r in O), kernel_errors=sum(len(r['errors']) for r in R))
    save('motion.json', dict(summary=s, joints=J, poses=O)); print(s)
    for r in J: print('PASS' if r['pass'] else 'FAIL', r['joint'], r['limit'], 'clear', [round(x, 1) for x in r['clear']], '; '.join(f"{q['a']}/{q['b']} {q['worst_mm3']:.0f} mm3 at {q['angles']}" for q in r['pairs'][:4]), len(r['pairs']))
    for r in O: print('PASS' if r['pass'] else 'FAIL', r['pose'], r['sole_tilt_deg'], r['forward_mm'], r['overlaps'][:6], r['outside_limits'])


if __name__ == '__main__': merge(args()[0]) if args()[1] == 'merge' else main(*args()[:2])
