"""Builds the jointed robot in FreeCAD's Assembly workbench.
FreeCAD's python.exe build.py EXPORT [OUT.FCStd]      or  freecadcmd build.py --pass EXPORT [OUT.FCStd]
The solids are the design's own exact solids (STEP), not FreeCAD sketches. Each different part is stored once and linked."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import FreeCAD as App, Part, JointObject
import time

BALLS = [(f'leg_{s}.rod_{k}', 'high', f'leg_{s}.crank_{k}', (x, 55, 0)) for s in 'lr' for k, x in (('a', 8.5), ('b', -8.5))]
SLIDES = [(f'act_body_{s}', 'slide', f'act_rod_{s}', 'slide') for s in 'lr']
name = lambda n: n.replace('.', '_')


def closing_frames(d):
    """The joints that close the loops. The design drives these loops by ratio, so it does not state them as joints."""
    out = []
    for a, fa, b, at in BALLS:
        F = np.eye(4); F[:3, 3] = at; F = S @ F @ S if d.U[b]['refl'] else F
        out.append((a.replace('rod_', 'rod_top_'), 'Ball', a, d.frame(a, fa, True), b, F))
    for a, fa, b, fb in SLIDES: out.append((a.replace('body', 'slide'), 'Cylindrical', a, d.frame(a, fa, False), b, d.frame(b, fb, False)))
    return out


def build(d, pose=None, log=print):
    pref = App.ParamGet('User parameter:BaseApp/Preferences/Mod/Assembly'); was = pref.GetBool('SolveInJointCreation', True)
    pref.SetBool('SolveInJointCreation', False)
    doc = App.newDocument('humanoid'); doc.UndoMode = 0
    asm = doc.addObject('Assembly::AssemblyObject', 'Robot'); asm.Label = 'Humanoid helper robot'
    group = asm.newObject('Assembly::JointGroup', 'Joints'); lib = doc.addObject('App::DocumentObjectGroup', 'Parts'); lib.Label = 'Parts (one of each)'
    parts = {}; T = d.poses(pose); O = {}; H = {}
    for n, u in d.U.items():
        k = (u['v'], u['refl'])
        if k not in parts:
            i = d.info[k[0]]; p, a = d.V[k[0]]; f = doc.addObject('Part::Feature', p.split('.')[0] + f'_{k[0]}' + '_mirrored' * k[1])
            f.Shape = d.shape(*k); f.Label = i['title'] + (f' ({a})' if a else '') + (' mirrored' if k[1] else ''); f.Visibility = False
            for t, q, v in (('String', 'DesignPart', p + (', ' + a if a else '')), ('String', 'DesignMaterial', i['material']), ('String', 'DesignColor', i['color']),
                            ('Bool', 'Bought', i['bought']), ('String', 'DesignMass', f"{i['mass']} kg stated" if i['mass'] else 'volume x density'), ('Density', 'DesignDensity', i['density'] * 1e-6)):
                f.addProperty('App::Property' + t, q, 'Design'); setattr(f, q, v)
            lib.addObject(f); parts[k] = f
    # FreeCAD's solver took over 6 minutes for 255 separate bodies, so bodies that are fixed together form one rigid link
    for r, bodies in d.links().items():
        g = asm.newObject('App::Part', 'Link_' + name(r)); g.Label = 'Link ' + r; g.Placement = placement(T[r])
        for n in bodies:
            u = d.U[n]; o = doc.addObject('App::Link', name(n)); g.addObject(o); o.LinkedObject = parts[u['v'], u['refl']]; o.Label = n
            o.Placement = placement(np.linalg.inv(T[r]) @ T[n]); O[n] = o; H[n] = g
    log(f'{len(H) and len(set(h.Name for h in H.values()))} rigid links, {len(O)} bodies from {len(parts)} stored shapes ({len(d.V)} different parts, some also mirrored)')
    g = group.newObject('App::FeaturePython', 'Ground_pelvis'); JointObject.GroundedJoint(g, H['pelvis'])

    def joint(n, kind, a, FA, b, FB, limit=None, note=None):
        j = group.newObject('App::FeaturePython', 'J_' + name(n)); JointObject.Joint(j, JointObject.JointTypes.index(kind)); j.Label = n
        j.Detach1 = j.Detach2 = True; j.Placement1, j.Placement2 = placement(FA), placement(FB)
        j.Reference1, j.Reference2 = [H[a], [O[a].Name + '.'] * 2], [H[b], [O[b].Name + '.'] * 2]
        j.Placement1, j.Placement2 = placement(FA), placement(FB)
        if limit: j.AngleMin, j.AngleMax = limit; j.EnableAngleMin = j.EnableAngleMax = True
        if note: j.addProperty('App::PropertyString', 'Follows', 'Design'); j.Follows = note
        if j.ViewObject: JointObject.ViewProviderJoint(j.ViewObject)
        return j
    for j in d.J:
        if j['kind'] == 'revolute': joint(j['name'], 'Revolute', j['A'], j['FA'], j['B'], j['FB'], j['limit'], f"{j['ratio']:.4g} x {j['follows']}, counted from {d.joint[j['follows']]['at']:g} deg" if j['follows'] else None)
    for c in closing_frames(d): joint(*c)
    pref.SetBool('SolveInJointCreation', was)
    return doc, asm, O, H


def off(O, H, T):
    """Largest distance in mm and angle in degrees between FreeCAD's placements and matrices T."""
    mm = deg = 0; who = ''
    for n, o in O.items():
        p = placement(T[n]); w = H[n].Placement * o.Placement; e = (w.Base - p.Base).Length; deg = max(deg, np.degrees((w.Rotation.inverted() * p.Rotation).Angle))
        if e > mm: mm, who = e, n
    return mm, deg, who


if __name__ == '__main__':
    a = args(); d = Design(a[0]); out = a[1] if len(a) > 1 else HERE + '/humanoid.FCStd'; t = time.time()
    doc, asm, O, H = build(d); print('built %.0f s' % (time.time() - t), flush=True); t = time.time(); doc.recompute(); print('recompute %.0f s' % (time.time() - t), flush=True)
    t = time.time(); r = asm.solve(); mm, deg, who = off(O, H, d.poses())
    print(f'solve code {r}, {time.time() - t:.1f} s, moved bodies by at most {mm:.2e} mm, {deg:.2e} deg {who}')
    bad = [o.Label for o in doc.Objects if not o.isValid()]; print('objects in error:', bad)
    doc.saveAs(out); print('%.1f MB' % (os.path.getsize(out) / 1e6))
    save('build.json', dict(bodies=len(O), stored_shapes=len([o for o in doc.Objects if o.TypeId == 'Part::Feature']), different_parts=len(d.V),
         rigid_links=len(d.links()), design_fixed_joints_now_inside_links=sum(j['kind'] == 'fixed' for j in d.J), joints=dict(revolute=sum(j['kind'] == 'revolute' for j in d.J), closing_ball=len(BALLS), closing_cylindrical=len(SLIDES), grounded=1),
         solve_code=r, solver_moved_mm=mm, solver_moved_deg=deg, objects_in_error=bad, file_MB=os.path.getsize(out) / 1e6, freecad='.'.join(App.Version()[:3])))
