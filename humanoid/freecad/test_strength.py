"""Stress in the main load-carrying parts, with CalculiX. FreeCAD's python.exe test_strength.py EXPORT [part ...]
Each part is on its own, held or loaded over the areas its screws and bearings touch. That leaves out the help it gets from its neighbours."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fem import *
import time

A = args(); d = Design(A[0]); WORK = A[0] + '/fem'; os.makedirs(WORK, exist_ok=True)
G = 9.81; KG = 38.7; BW = KG * G; YIELD = 503.; RS03, RS02, RS00, RS05 = 60e3, 17e3, 14e3, 5.5e3   # N mm
R = json.load(open(RESULTS + '/solids.json'))['parts']; T0 = d.poses({k: 0 for k in d.rest})


def carried(root, extra=0, at=None):
    """Mass and balance point of the bodies beyond a joint in the zero pose, plus a payload held at 'at'."""
    down = {root}; n = 0
    while n != len(down):
        n = len(down)
        for j in d.J:
            if j['A'] in down: down.add(j['B'])
    m = 0; c = np.zeros(3)
    for b in down: r = R[d.U[b]['v']]; m += r['kg']; c += r['kg'] * (T0[b] @ np.array(r['com'] + [1.]))[:3]
    if extra: m += extra; c += extra * np.array(at, float)
    return m, c / m


palm = T0['arm_l.hand.palm'] @ np.append(R[d.U['arm_l.hand.palm']['v']]['com'], 1); palm = palm[:3] - [0, 0, 40]   # held load, just below the palm
arm, fore, hand = carried('arm_l.shoulder_yoke', 2, palm), carried('arm_l.forearm', 2, palm), carried('arm_l.wrist_yoke', 2, palm)
upper = carried('chest'); upper = (upper[0] + 4, upper[1])
elbow_to_c = np.linalg.norm(fore[1] - [214, 0, 955]); flange_to_c = 1110 - fore[1][2]
print('carried: whole arm + 2 kg %.2f kg; from elbow %.2f kg, %.0f mm below the elbow; from wrist %.2f kg; above the waist + 4 kg %.2f kg' % (arm[0], fore[0], elbow_to_c, hand[0], upper[0]), flush=True)
part = {p + (' ' + a if a else ''): v for v, (p, a) in enumerate(d.V)}   # different part numbers by name
HIP = pads('z', 734, [(153.95, -6.34), (149.61, 18.25), (86.39, 18.25), (82.05, -6.34)], 4)         # 4 yaw motor screws
SPACER = lambda P: (abs(P[:, 2] - 734) < .01) & (np.hypot(P[:, 0] - 118, P[:, 1]) > 33) & (np.hypot(P[:, 0] - 118, P[:, 1]) < 39.5)
PIN = cyl('y', (118, 800), 8, 30.5, 37.5)
disc = lambda axis, value, at, r: pads(axis, value, [at], r)
def hip(p): return {
    'one leg, 2 x weight, roll motor at peak': [(p, (0, 0, 2 * BW), (0, RS03, 0), (118, 0, 734))],
    'one leg, 2 x weight, all three hip motors at peak': [(p, (0, 0, 2 * BW), (RS03, RS03, RS02), (118, 0, 734))]}
CUP = cyl('x', (0, 440), 53.2, 98, 142)
THIGH = {'one leg, 2 x weight, knee motor at peak': [(CUP, (0, 0, 2 * BW), (RS03, 0, 0), (118, 0, 440))],
         'one leg, 2 x weight, knee, roll and yaw motors at peak': [(CUP, (0, 0, 2 * BW), (RS03, RS03, RS02), (118, 0, 440))]}
HINGE = any_of(cyl('x', (0, 960), 6.15, 30, 38), cyl('x', (0, 960), 6.15, -38, -30)); LUGS = any_of(cyl('x', (70, 920), 2.5, 47, 54.5), cyl('x', (70, 920), 2.5, -54.5, -47))
ELBOW = cyl('x', (0, 955), 39.5, 199, 232.5); FRONT, BACK = [(95, -72), (141, -72)], [(95, 48), (141, 48)]
STUD = lambda lo, hi: (cyl('x', (55, 90), 3, lo, hi), (0, 0, RS02 / 55), (0, 0, 0), None)

# name: (different parts, held patch, {case: loads}, how it is held and loaded, held sideways only)
C = {
 'hip_bracket at its screws': (['hip_bracket.part'], pads('y', -27.5, ring((118, 800), 30.36, 6, 90), 4), hip(HIP),
    'Held within 4 mm of the 6 roll motor screws, loaded within 4 mm of the 4 yaw motor screws. The back plate that shares the load is left out.', None),
 'hip_bracket over its faces': (['hip_bracket.part'], disc('y', -27.5, (118, 800), 23), hip(SPACER),
    'Held over the whole boss that the roll motor clamps, loaded where the motor spacer presses. The back plate is left out.', None),
 'hip_bracket with back plate': (['hip_bracket.part', 'hip_back.part'], disc('y', -27.5, (118, 800), 23), hip(SPACER),
    'Held and loaded over its faces, with the back plate joined on as one piece and its bore held sideways by the motor pin (which really has 0.15 mm of play).', (PIN, (1, 3))),
 'hip_bracket pin free': (['hip_bracket.part', 'hip_back.part'], disc('y', -27.5, (118, 800), 23), hip(SPACER),
    'The back plate joined on, held and loaded over its faces, but nothing holds the back plate at the pin. bore_moves_mm is how far its bore moves sideways: the pin touches after 0.15 mm.', None),
 'thigh at its screws': (['thigh.part'], pads('z', 688, [(112, -10.392), (112, 10.392), (124, -10.392), (124, 10.392)], 4.5), THIGH,
    'Held within 4.5 mm of the 4 yaw motor screws, loaded over the knee motor cup.', None),
 'thigh over its face': (['thigh.part'], disc('z', 688, (118, 0), 15), THIGH,
    "Held over the yaw motor's 30 mm output face, loaded over the knee motor cup.", None),
 'knee (shin_side outer)': (['shin_side.part outer: 1'], pads('x', 145.5, ring((0, 440), 30.36, 6, 0), 4), {
    'one leg, 2 x weight, knee motor at peak, one plate alone': [(cyl('x', (0, 90), 5.05, 147, 155), (0, RS03 / 350, 2 * BW), (0, 0, 0), (151, 0, 90))]},
    'Held at 6 knee motor screws, loaded at the ankle bolt hole. The inner plate and spacer are left out.', None),
 'foot': (['foot.part'], any_of(cyl('y', (118, 90), 5.05, -36, -27), cyl('y', (118, 90), 5.05, 27, 33)), {
    'landing flat, 2 x weight': [(pads('z', 10, FRONT + BACK, 9), (0, 0, 2 * BW), (0, 0, 0), (118, 0, 10))],
    'on the toes, both calf motors at peak': [(pads('z', 10, FRONT, 9), (0, 0, 2 * RS02 / 72), (0, 0, 0), (118, -72, 10)), STUD(133.1, 138.1), STUD(97.9, 102.9)]},
    'Held at the two ankle bolt holes, loaded at the load cells and the rod studs.', None),
 'waist_yoke': (['waist_yoke.part'], pads('z', 920, ring((0, 0), 24, 6, 0), 4), {
    'upper body 2 x weight, 0.5 g sideways, actuators and waist motor at peak': [
        (HINGE, (.5 * G * upper[0], 0, -2 * G * upper[0] + 600), (0, 0, RS02), (0, 0, 960)), (HINGE, (0, 0, 0), (0, .5 * G * upper[0] * (upper[1][2] - 960), 0), None), (LUGS, (0, 0, -600), (0, 0, 0), (0, 70, 920))]},
    'Held at 6 waist motor screws, loaded at the hinge and the two 300 N actuator lugs.', None),
 'shoulder_yoke': (['shoulder_yoke.part'], pads('x', 144, ring((0, 1215), 30.36, 6, 30), 4), {
    'arm + 2 kg at 2 x weight, pitch and roll motors at peak': [(cyl('y', (214, 1215), 39.5, -18.5, 18), (0, 0, -2 * G * arm[0]), (RS03, RS02, 0), (214, 0, 1215))]},
    'Held at 6 pitch motor screws, loaded over the roll motor cup.', None),
 'upper_arm': (['upper_arm.part'], pads('z', 1110, [(207.25, -11.691), (207.25, 11.691), (220.75, -11.691), (220.75, 11.691)], 3), {
    'arm straight out, forearm + 2 kg at 2 x weight': [(ELBOW, (0, -2 * G * fore[0], 0), (0, 0, 0), (214, 0, fore[1][2]))],
    'elbow and yaw motors at peak, 2 x weight': [(ELBOW, (0, 0, -2 * G * fore[0]), (RS02, 0, RS00), (214, 0, 955))]},
    'Held at 4 M3 yaw motor screws, loaded over the elbow motor cup.', None),
 'forearm': (['forearm.part'], pads('x', 236.5, ring((0, 955), 24, 6, 0), 4), {
    'forearm straight out, hand + 2 kg at 2 x weight, twist motor at peak': [(pads('z', 840, ring((214, 0), 38.5, 4, 45), 3), (0, -2 * G * hand[0], 0), (0, 0, RS05), (214, 0, hand[1][2]))]},
    'Held at 6 elbow motor screws, loaded at the 4 wrist motor screws. The side plate is left out.', None),
 'neck_mount hoist': (['neck_mount.part'], any_of(face('x', 78), face('x', -78)), {
    'hanging from both eyes, 2 x weight': [(pads('z', 1269, [(62, 0)], 8), (0, 0, BW), (0, 0, 0), None), (pads('z', 1269, [(-62, 0)], 8), (0, 0, BW), (0, 0, 0), None)],
    'one strap slack: one eye takes 2 x weight': [(pads('z', 1269, [(62, 0)], 8), (0, 0, 2 * BW), (0, 0, 0), None)]},
    'Held at its two end faces, pulled at the eyes.', None),
}
SIZE = 3.5; MOST = 90000   # mm; elements


def run(name, parts, fix, cases, slide, h, curve):
    from scipy.spatial import cKDTree
    t = time.time(); V = [part[p] for p in parts]; shape = d.shape(V[0])
    for k in V[1:]: shape = shape.fuse(d.shape(k)).removeSplitter()
    while True:
        tag = re.sub(r'\W+', '_', name) + f'_{h:.2g}'; X, tri, tet = mesh(shape, h, WORK, tag, curve)
        if len(tet) <= MOST: break
        h *= 1.12; curve = max(6, curve * .85)
    res, touched, held = solve(X, tri, tet, fix, cases, WORK, tag, slide=slide); out = {}
    for c, (n, S6, U, RF) in res.items():
        s = mises(S6); i = s.argmax(); far = cKDTree(X[touched]).query(X[n])[0] > 2; k = np.nonzero(far)[0][s[far].argmax()]
        F = sum(np.array(l[1], float) for l in cases[c]); hold = RF[np.isin(n, held)].sum(0)
        out[c] = dict(peak_MPa=s[i], peak_at=X[n[i]].round(1).tolist(), factor=YIELD / s[i], away_MPa=s[k], away_at=X[n[k]].round(1).tolist(), away_factor=YIELD / s[k],
                      moves_mm=np.linalg.norm(U, axis=1).max(), reaction_error_N=np.abs(hold + F).max())
        if name in ('hip_bracket pin free', 'hip_bracket with back plate'): b = PIN(X[n]); out[c]['bore_moves_mm'] = float(np.linalg.norm(U[b].mean(0)[[0, 2]]))
    for e in ('msh', 'inp', 'frd', 'brep'): os.remove(f'{WORK}/{tag}.{e}')
    return dict(h=h, elements=len(tet), nodes=len(np.unique(tet)), mesh_volume_error_pct=100 * (volume(X, tet) / sum(R[k]['volume_mm3'] for k in V) - 1), seconds=time.time() - t, cases=out)


if __name__ == '__main__':
    for name, (parts, fix, cases, words, slide) in C.items():
        if A[1:] and not any(name.startswith(x) for x in A[1:]): continue
        runs = []
        for f, cu in ((1.5, 7), (.85, 12)):
            r = run(name, parts, fix, cases, slide, SIZE * f, cu); runs.append(r)
            print(f"{name}: {r['elements']} elements, volume {r['mesh_volume_error_pct']:.2f} %, {r['seconds']:.0f} s", flush=True)
            for c, x in r['cases'].items(): print('   %-62s peak %6.1f MPa at %s x%.2f | away %6.1f at %s x%.2f | %.3f mm | reaction off %.3g N' % (c, x['peak_MPa'], x['peak_at'], x['factor'], x['away_MPa'], x['away_at'], x['away_factor'], x['moves_mm'], x['reaction_error_N']), flush=True)
        save('strength_' + re.sub(r'\W+', '_', name).strip('_') + '.json', dict(part=name, held_and_loaded=words, material='7075-T6', yield_MPa=YIELD, coarse=runs[0], fine=runs[1]))
