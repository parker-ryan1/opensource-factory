"""Overlaps between every pair of solids in the default pose. FreeCAD's python.exe test_overlap.py EXPORT"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clash import *
import time   # after FreeCAD, whose start-up clears some names

d = Design(args()[0]); t = time.time(); c = Clash(d); print('loaded %.0f s' % (time.time() - t), flush=True)
T = d.poses(); P = c.pairs(T, list(d.U)); link = {n: r for r, l in d.links().items() for n in l}
print(len(P), 'pairs with meeting boxes', flush=True); out = []; touch = 0; odd = []
for a, b in P:
    v, w, hit = c.shared(T, a, b, check=True); touch += hit
    if w is not None and abs(v - w) > max(.5, .02 * v): odd.append([a, b, v, w])
    if v > TOUCH or v != v:
        o = d.info; out.append(dict(a=a, b=b, mm3=v, by_cut=w, same_link=link[a] == link[b], materials=[o[d.U[a]['v']]['material'], o[d.U[b]['v']]['material']]))
# pairs called apart must really be apart: measure a sample exactly
apart = [p for p in P if c.shared(T, *p) == 0 and not c.near(c.s[d.U[p[0]]['k']], (lambda B: (setattr(B, 'Placement', placement(np.linalg.inv(T[p[0]]) @ T[p[1]]) * B.Placement), B)[1])(Part.Shape(c.s[d.U[p[1]]['k']])))]
wrong = []; sample = apart[::max(1, len(apart) // 40)]
for a, b in sample:
    B = Part.Shape(c.s[d.U[b]['k']]); B.Placement = placement(np.linalg.inv(T[a]) @ T[b]) * B.Placement
    g = c.s[d.U[a]['k']].distToShape(B)[0]
    if g < .02 - DEFLECTION / 2 or g == 0: wrong.append([a, b, g])
print('sample of', len(sample), 'pairs called apart, wrongly:', wrong, flush=True)
# control: the test must see overlaps that are there
box = Part.makeBox(10, 10, 10); box2 = Part.makeBox(10, 10, 10, FreeCAD.Vector(9, 0, 0)); [q.tessellate(.05) for q in (box, box2)]
T2 = dict(T); T2['leg_l.foot'] = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 2], [0, 0, 0, 1.]]) @ T['leg_l.foot']
control = dict(boxes_mm3=box.common(box2).Volume, boxes_seen=c.near(box, box2), foot_raised_2mm={b: round(c.shared(T2, 'leg_l.foot', b), 1) for b in d.U if b.startswith('leg_l') and b != 'leg_l.foot' and c.pairs(T2, ['leg_l.foot'], [b])})
control['foot_raised_2mm'] = {k: v for k, v in control['foot_raised_2mm'].items() if v > TOUCH}; print('control', control, flush=True)
# the curved covers have imprecise volume figures, so where the two volume sums disagree, look for points of one part inside the other
deep = []
for a, b, v, w in odd:
    B = Part.Shape(c.s[d.U[b]['k']]); B.Placement = placement(np.linalg.inv(T[a]) @ T[b]) * B.Placement; A = c.s[d.U[a]['k']]; worst = 0; count = 0
    for P1, Q in ((A, B), (B, A)):
        pts, tri = Q.tessellate(.05); pts = [(pts[i] + pts[j] + pts[k]) / 3 for i, j, k in tri] + pts; skin = Part.Compound(P1.Faces)
        for p in pts[::max(1, len(pts) // 1500)]:
            count += 1
            if P1.BoundBox.isInside(p) and P1.isInside(p, 1e-3, False): worst = max(worst, skin.distToShape(Part.Vertex(p))[0])
    deep.append(dict(a=a, b=b, points=count, deepest_mm=worst)); print(deep[-1], flush=True)
out.sort(key=lambda r: -r['mm3'])
save('overlap_default.json', dict(pairs_boxes=len(P), pairs_touching=touch, overlaps=out, apart_sample=len(sample), apart_sample_wrong=wrong, boolean_disagreements=odd, disagreements_checked_by_points=deep, control=control, errors=c.errors))
print(len(P), touch, len(out), 'odd', odd, c.errors, '%.0f s' % (time.time() - t))
for r in out:
    if 'r.' not in r['a'][:7]: print('%-24s %-24s %10.2f %10.2f %s' % (r['a'], r['b'], r['mm3'], r['by_cut'], r['same_link']))
