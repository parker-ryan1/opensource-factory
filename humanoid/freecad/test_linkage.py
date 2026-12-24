"""Do the calf cranks and push rods, and the waist actuators, stay connected over their range?
1. The design's fixed ratios: how far apart the ends would be if the linkage followed them exactly.
2. FreeCAD's assembly solver, with real ball and cylindrical joints closing the loops: does it close them, and where do the parts go?
FreeCAD's python.exe test_linkage.py EXPORT"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from build import build, off, closing_frames, BALLS
import time

d = Design(args()[0]); close = closing_frames(d); q0 = {k: 0 for k in d.rest}
def gaps(T):
    """For each closing joint: distance between ball centres, or sideways distance of rod from tube axis."""
    g = {}
    for n, kind, a, FA, b, FB in close:
        A, B = T[a] @ FA, T[b] @ FB; v = B[:3, 3] - A[:3, 3]
        if kind == 'Ball': g[n] = float(np.linalg.norm(v))
        else: z = A[:3, 2]; tilt = np.degrees(np.arccos(min(1, abs(z @ B[:3, 2])))); far = B[:3, 3] + B[:3, 2] * 40; w = far - A[:3, 3]; g[n] = float(max(np.linalg.norm(v - z * (v @ z)), np.linalg.norm(w - z * (w @ z)))); g[n + ' tilt deg'] = float(tilt)
    return g

calf = {}
for p in range(-28, 29, 2):
    for r in range(-12, 13, 2):
        for k, v in gaps(d.poses({f'leg_{s}.{j}': x for s in 'lr' for j, x in (('ankle_pitch', p), ('ankle_roll', r))})).items():
            if 'rod_top' in k and v > calf.get(k, (-1,))[0]: calf[k] = (v, p, r)
waist = {}; length = {}
for b in range(-5, 31):
    T = d.poses({'waist_bend': b}); g = gaps(T); length[b] = float(np.linalg.norm((T['act_rod_l'] @ d.U['act_rod_l']['F']['eye_at'])[:3, 3] - (T['act_body_l'] @ d.U['act_body_l']['F']['eye_at'])[:3, 3]))
    for k, v in g.items():
        if 'act' in k and v > waist.get(k, (-1,))[0]: waist[k] = (v, b)
stroke = max(length.values()) - min(length.values())
print('calf rods, ratio only: worst gap mm at (pitch, roll)', calf); print('waist, ratio only', waist, 'actuator length %.1f to %.1f mm, stroke used %.1f of 50 mm' % (min(length.values()), max(length.values()), stroke), flush=True)

doc, asm, O, H = build(d); mat = lambda p: np.array(p.Matrix.A).reshape(4, 4)
def tried(q):
    T = d.poses(q)
    for r, l in d.links().items(): H[r].Placement = placement(T[r])
    t = time.time(); code = asm.solve(); N = {n: mat(H[n].Placement * O[n].Placement) for n in O}; mm, deg, who = off(O, H, T)
    ang = {}
    for n in ('leg_l.ankle_pitch', 'leg_l.ankle_roll', 'leg_l.knee', 'waist_bend', 'leg_l.crank_a_turn', 'leg_l.crank_b_turn', 'leg_l.crank_a_pitch', 'leg_l.crank_b_pitch', 'act_l_tilt'):
        j = d.joint[n]; M = np.linalg.inv(N[j['A']] @ j['FA']) @ N[j['B']] @ j['FB']; ang[n] = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    want = d.angles(q); apart = max(np.linalg.norm((N[j['A']] @ j['FA'])[:3, 3] - (N[j['B']] @ j['FB'])[:3, 3]) for j in d.J)
    ca = abs(ang['leg_l.crank_a_turn'] + ang['leg_l.crank_a_pitch'] - want['leg_l.crank_a_turn'] - want['leg_l.crank_a_pitch']); cb = abs(ang['leg_l.crank_b_turn'] + ang['leg_l.crank_b_pitch'] - want['leg_l.crank_b_turn'] - want['leg_l.crank_b_pitch'])
    g = gaps(N); r = dict(pose=q, solver_code=code, seconds=round(time.time() - t, 1), gap_before_mm=max(v for k, v in gaps(T).items() if 'tilt' not in k), gap_after_mm=max(v for k, v in g.items() if 'tilt' not in k), other_joints_apart_mm=float(apart), largest_origin_move_mm=mm, largest_turn_deg=deg, angles_after=ang, crank_angle_off_ratio_deg=max(ca, cb))
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != 'angles_after'}, {k: round(v, 2) for k, v in ang.items()}, flush=True); return r

poses = [{}] + [{f'leg_{s}.{j}': x for s in 'lr' for j, x in (('ankle_pitch', p), ('ankle_roll', r))} for p, r in ((28, 12), (28, -12), (-28, 12), (-28, -12), (28, 0), (0, 12), (-14, 6))] + [{'waist_bend': b} for b in (-5, 10, 20, 30)] + [{'leg_l.knee': 90, 'hip_pitch_l': 60, 'leg_l.ankle_pitch': 25}]
S_ = [tried(q) for q in poses]; limit = tried({'leg_l.knee': 120})
res = dict(ratio_only=dict(calf_worst_gap_mm_pitch_roll=calf, waist_worst=waist, actuator_length_mm=[min(length.values()), max(length.values())], stroke_used_mm=stroke, stroke_available_mm=50),
           solver=S_, solver_pass=all(r['solver_code'] == 0 and r['gap_after_mm'] < .01 and r['other_joints_apart_mm'] < .01 for r in S_), knee_past_its_limit=limit)
save('linkage.json', res); print('solver closes every loop:', res['solver_pass'], '| knee asked for 120, limit 100, ends at %.1f' % limit['angles_after']['leg_l.knee'])
