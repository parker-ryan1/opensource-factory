"""Checks every different solid, the total weight, the balance point, and every body's position.
FreeCAD's python.exe test_solids.py EXPORT"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import Part

p_name = lambda r: (r['part'] + ' ' + r['args']).strip()
d = Design(args()[0]); out = []; bad = []
def meshed(s, h):
    """Volume and balance point of a fine mesh of the exact solid. FreeCAD's own Volume figure uses a fixed number of
    sample points per face and comes out up to several percent wrong on some of the curved covers."""
    q, k = s.tessellate(h); t = np.array([[a.x, a.y, a.z] for a in q])[np.array(k)]
    v = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6
    return v.sum(), (v[:, None] * t.sum(1) / 4).sum(0) / v.sum()


for v, (p, a) in enumerate(d.V):
    s = d.shape(v); t = read_stl(f'{d.X}/out/zz{v}.stl'); i = d.info[v]
    stl = np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6
    coarse, _ = meshed(s, .05); vol, com = meshed(s, .01)
    r = dict(v=v, part=p, args=a, solids=len(s.Solids), valid=s.isValid(), closed=all(q.isClosed() for q in s.Shells),
             volume_mm3=vol, mesh_change_pct=100 * (coarse / vol - 1), stl_mm3=stl, stl_diff_pct=100 * (stl / vol - 1), freecad_volume_diff_pct=100 * (s.Volume / vol - 1),
             faces=len(s.Faces), size=[round(x, 2) for x in (s.BoundBox.XLength, s.BoundBox.YLength, s.BoundBox.ZLength)],
             material=i['material'], kg=i['mass'] or vol * i['density'] * 1e-6, mass_from='stated' if i['mass'] else 'volume x density', com=com.tolist())
    p = np.unique(np.round(t.reshape(-1, 3), 4), axis=0); p = p[::max(1, len(p) // 60)]; c = Part.Compound(s.Faces)
    r['stl_corner_to_solid_mm'] = max(Part.Vertex(*map(float, q)).distToShape(c)[0] for q in p)
    r['pass'] = r['solids'] == 1 and r['valid'] and r['closed'] and abs(r['stl_diff_pct']) < 1 and r['stl_corner_to_solid_mm'] < .01
    out.append(r)
T = d.poses(); P = d.places(); kg = 0; mc = np.zeros(3); stated = 0
for n, u in d.U.items():
    r = out[u['v']]; c = np.array(r['com'] + [1.]); kg += r['kg']; stated += r['kg'] * (r['mass_from'] == 'stated')
    if u['refl']: c[0] *= -1
    mc += r['kg'] * (T[n] @ c)[:3]
pos = max(np.abs(P[n][:3, 3] - T[n][:3, 3]).max() for n in T); rot = max(np.abs(P[n][:3, :3] - T[n][:3, :3]).max() for n in T)
w = max(out, key=lambda r: abs(r['stl_diff_pct']))
res = dict(different_parts=len(out), bodies=len(T), all_valid_closed=all(r['valid'] and r['closed'] for r in out), worst_volume_diff=[w['part'], w['args'], w['stl_diff_pct']], worst_stl_corner_mm=max(r['stl_corner_to_solid_mm'] for r in out),
           freecad_volume_off_over_1pct=[[p_name(r), round(r['freecad_volume_diff_pct'], 2)] for r in out if abs(r['freecad_volume_diff_pct']) >= 1],
           total_kg=kg, kg_from_stated_masses=stated, target_kg=38.7, balance_point_mm=(mc / kg).tolist(), largest_position_error_mm=pos, largest_axis_error=rot,
           failed=[p_name(r) for r in out if not r['pass']], several_solids=[[r['part'], r['args'], r['solids']] for r in out if r['solids'] != 1])
save('solids.json', dict(summary=res, parts=out)); print(json.dumps(res, indent=1))
