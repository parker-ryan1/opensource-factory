"""Checks the finite element method against hand sums. FreeCAD's python.exe test_fem_check.py EXPORT"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fem import *
F0 = args()[0]; d = Design(F0); W = F0 + '/fem'; os.makedirs(W, exist_ok=True); out = {}

# 1. a plain bar, 100 x 10 x 10 mm, held at one end, 100 N across the other
X, tri, tet = mesh(Part.makeBox(100, 10, 10, App.Vector(0, -5, -5)), 2.5, W, 'bar')
r, _, _ = solve(X, tri, tet, face('x', 0), {'bend': [(face('x', 100), (0, 0, -100), (0, 0, 0), None)], 'twist': [(face('x', 100), (0, 0, 0), (10000, 0, 0), None)]}, W, 'bar')
n, S6, U, _ = r['bend']; p = X[n]; top = (abs(p[:, 0] - 50) < 1.5) & (p[:, 2] > 4.99); k = np.polyfit(p[top, 0], S6[top, 0], 1)
hand = 100 * 50 * 5 / (10 ** 4 / 12); fe = np.polyval(k, 50); out['bar bending at mid length, MPa'] = [hand, fe]
out['bar end deflection, mm'] = [100 * 100 ** 3 / (3 * 71700 * 10 ** 4 / 12) * (1 + .6 * (1 + .33) * (10 / 100) ** 2), -U[abs(p[:, 0] - 100) < .01, 2].mean()]
n, S6, U, _ = r['twist']; p = X[n]; mid = (abs(p[:, 0] - 50) < 3) & (abs(p[:, 1]) > 4.99) & (abs(p[:, 2]) < 1); out['bar twist, mid-face shear, MPa'] = [10000 / (.208 * 1000), np.sqrt(S6[mid, 3] ** 2 + S6[mid, 5] ** 2).max()]

# 2. the thigh's I-beam at z = 610 (solid web between two windows), 60 Nm bending and 759 N along it
T, A, Fz = 60000., [], 2 * 38.7 * 9.81
corner = 6; a = (1 - np.pi / 4) * corner ** 2; yc = 23 - corner * (10 - 3 * np.pi) / (12 - 3 * np.pi)   # area and height of a rounded-off corner
I = 34 * 46 ** 3 / 12 - 22 * (46 ** 3 - 10 ** 3) / 12 - 4 * a * yc ** 2; area = 34 * 46 - 22 * 36 - 4 * a
pad = pads('z', 688, [(112, -10.392), (112, 10.392), (124, -10.392), (124, 10.392)], 4.5)
X, tri, tet = mesh(d.shape(d.V.index(['thigh.part', ''])), 4, W, 'thigh_check', 9)
r, _, _ = solve(X, tri, tet, pad, {'a': [(cyl('x', (0, 440), 53.2, 98, 138), (0, 0, Fz), (T, 0, 0), (118, 0, 440))]}, W, 'thigh_check')
n, S6, U, _ = r['a']; p = X[n]; s = abs(p[:, 2] - 610) < 4; edge = s & (abs(p[:, 1]) > 22.99)
g = np.polyfit(p[edge, 1], S6[edge, 2], 1); out['thigh edge stress from bending, MPa'] = [T * 23 / I, abs(g[0] * 23)]
at = np.zeros(X.shape[0], int); at[n] = np.arange(len(n)); q = X[tet[:, :4]]; mid = abs(q.mean(1)[:, 2] - 610) < 4; vol = abs(np.linalg.det(q[:, 1:] - q[:, :1]))[mid]
out['thigh mean stress along it, MPa'] = [Fz / area, abs((S6[at[tet[mid, :4]], 2].mean(1) * vol).sum() / vol.sum())]
res = {k: dict(hand=h, finite_element=f, difference_pct=100 * (f / h - 1), **{'pass': abs(f / h - 1) < .05}) for k, (h, f) in out.items()}
save('fem_check.json', res); [print('%-40s hand %8.3f  finite element %8.3f  %+.1f %% %s' % (k, v['hand'], v['finite_element'], v['difference_pct'], 'PASS' if v['pass'] else 'FAIL')) for k, v in res.items()]
