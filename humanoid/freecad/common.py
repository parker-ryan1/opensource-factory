"""Reads the design export and works out where every body sits. Shared by the build and test scripts.

An EXPORT folder holds: uses.json (bodies, joints, different parts), places.txt (positions printed by the source CAD),
project/ (the design's text files), step/zzN.step (exact solid of different part N) and out/zzN.stl (its mesh)."""
import json, os, re, sys
import numpy as np
try: import FreeCAD  # must come before Part
except ImportError: pass

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, 'results')
# g/cm3, only for parts whose file states neither a mass nor a density
RHO = {'7075-T6': 2.81, '6061-T6': 2.70, '304 stainless': 8.0, '1018 steel': 7.87, 'PETG': 1.27, 'PA12': 1.01,
       'ABS': 1.04, 'FR4': 1.85, 'polycarbonate': 1.20}
S, E, D = np.diag([-1., 1, 1, 1]), np.diag([1., -1, 1, 1]), np.diag([1., 1, -1, 1])


def args():
    """Script arguments, whether started with python.exe or with 'freecadcmd script.py --pass ...'."""
    a = sys.argv
    return a[a.index('--pass') + 1:] if '--pass' in a else a[1:]


def save(name, data):
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, name), 'w', encoding='utf8', newline='\n') as f:
        json.dump(data, f, indent=1, default=lambda x: x.item())


def rz(deg):
    q = np.radians(deg); M = np.eye(4); M[:2, :2] = [[np.cos(q), -np.sin(q)], [np.sin(q), np.cos(q)]]; return M


def read_stl(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[80:84], 'little')
    t = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('c', '<u2')])
    return np.frombuffer(b, dtype=t, offset=84, count=n)['v'].astype(float)


class Design:
    def __init__(self, folder):
        self.X = folder; d = json.load(open(folder + '/uses.json', encoding='utf8'))
        self.V = d['V']; self.U = {u['name']: u for u in d['U']}; self._text = {}
        for u in self.U.values():
            u['limb'] = u['name'].startswith(('leg_r', 'arm_r'))
            u['refl'] = u['limb'] != u['mirror']
            u['F'] = self.frames(u['part'], u['args'])
        self.info = [self.part_info(p) for p, _ in self.V]
        self.J = d['J']; self.joint = {}
        for j in self.J:
            j['A'], j['fa'] = j['a'].rsplit('.', 1); j['B'], j['fb'] = j['b'].rsplit('.', 1); r = j['rest']
            m = re.search(r'limit: (-?[\d.]+)\.\.(-?[\d.]+)', r); j['limit'] = [float(m[1]), float(m[2])] if m else None
            m = re.search(r'\bat: (-?[\d.]+) deg', r); j['at'] = float(m[1]) if m else 0.
            m = re.search(r'follows: (\w+), ratio: ([-\d./ ]+)', r)
            j['follows'] = (j['name'].rsplit('.', 1)[0] + '.' if '.' in j['name'] else '') + m[1] if m else None
            j['ratio'] = eval(m[2], {'__builtins__': {}}) if m else None
            both = self.U[j['A']]['limb'] and self.U[j['B']]['limb']
            j['FA'], j['FB'] = self.frame(j['A'], j['fa'], both), self.frame(j['B'], j['fb'], both)
            self.joint[j['name']] = j
        self.rest = {j['name']: j['at'] for j in self.J if j['kind'] == 'revolute' and not j['follows']}

    def text(self, p):
        if p not in self._text: self._text[p] = open(f'{self.X}/project/{p}.txt', encoding='utf8').read()
        return self._text[p]

    def frames(self, p, a):
        t = self.text(p); env = {m[0]: float(m[1]) for m in re.findall(r'param (\w+): \w+ = ([-\d.]+)', t)}
        for q in filter(None, a.split(', ')): k, v = q.split(':'); env[k] = float(v)
        F = {}
        for n, o, z, x in re.findall(r'frame (\w+) = place\(origin: \[([^\]]*)\], z: \[([^\]]*)\], x: \[([^\]]*)\]\)', t):
            o, z, x = (np.array([eval(q, {'__builtins__': {}}, env) for q in s.split(',')], float) for s in (o, z, x))
            M = np.eye(4); M[:3, :3] = np.c_[x, np.cross(z, x), z]; M[:3, 3] = o; F[n] = M
        return F

    def frame(self, body, f, both):
        """A joint frame in the body's own axes. A reflected body keeps a right-handed frame: inside a mirrored limb
        the z axis is turned round, so the joint has the same angle and limits as on the left side."""
        u = self.U[body]; F = u['F'][f]
        return S @ F @ (D if both else E) if u['refl'] else F

    def part_info(self, p):
        t = self.text(p); m = re.search(r'\bmass ([\d.]+) g', t); d = re.search(r'density: ([\d.]+)', t)
        mat = re.search(r'material "([^"]+)"', t)[1]; c = re.search(r'\bcolor "(#\w{6})"', t)
        return dict(title=re.search(r'part "([^"]+)"', t)[1], material=mat, mass=float(m[1]) / 1000 if m else None,
                    density=float(d[1]) * 1000 if d else RHO[mat], color=c[1] if c else '#999999',
                    bought=bool(re.search(r'^\s*bought', t, re.M)))

    def angles(self, pose=None):
        q = dict(self.rest); q.update(pose or {})
        for j in self.J:
            # the source CAD counts a follower from its leader's default angle, not from zero
            if j['follows']: q[j['name']] = (q[j['follows']] - self.joint[j['follows']]['at']) * j['ratio']
        return q

    def poses(self, pose=None):
        """World matrix of every body: T_b = T_a F_a Rz(q) inv(F_b)."""
        q = self.angles(pose); T = {'pelvis': np.eye(4)}; todo = self.J
        while todo:
            left = []
            for j in todo:
                R = j['FA'] @ rz(q.get(j['name'], 0)) @ np.linalg.inv(j['FB'])
                if j['A'] in T: T[j['B']] = T[j['A']] @ R
                elif j['B'] in T: T[j['A']] = T[j['B']] @ np.linalg.inv(R)
                else: left.append(j)
            assert len(left) < len(todo), 'bodies with no joint to the pelvis: %s' % [j['name'] for j in left]
            todo = left
        return T

    def links(self):
        """Bodies joined by fixed joints, as {root body: [bodies]}."""
        up = {n: n for n in self.U}
        def find(n):
            while up[n] != n: n = up[n]
            return n
        for j in self.J:
            if j['kind'] == 'fixed': up[find(j['B'])] = find(j['A'])
        L = {}
        for n in self.U: L.setdefault(find(n), []).append(n)
        return L

    def shape(self, v, refl=False):
        """The exact solid of different part v (reflected in x=0 for right-hand copies)."""
        import FreeCAD as App, Part
        os.makedirs(self.X + '/brep', exist_ok=True); f = f'{self.X}/brep/zz{v}.brep'; s = Part.Shape()
        step = f'{self.X}/step/zz{v}.step'
        if os.path.exists(f) and os.path.getmtime(f) >= os.path.getmtime(step): s.read(f)
        else:
            s.read(step)
            if s.ShapeType == 'Compound' and len(s.Solids) == 1: s = s.Solids[0]
            s.exportBrep(f)
        return s.mirror(App.Vector(0, 0, 0), App.Vector(1, 0, 0)) if refl else s

    def places(self, file='places.txt'):
        P = {}
        for l in open(f'{self.X}/{file}', encoding='utf8'):
            m = re.match(r'main\.asm#(\S+) .*origin \[([^\]]*)\] mm, x \[([^\]]*)\], y \[([^\]]*)\], z \[([^\]]*)\]', l)
            if m:
                o, x, y, z = (np.array([float(k) for k in m[i].split(',')]) for i in (2, 3, 4, 5))
                M = np.eye(4); M[:3, :3] = np.c_[x, y, z]; M[:3, 3] = o; P[m[1]] = M
        return P


def placement(M):
    import FreeCAD as App
    return App.Placement(App.Matrix(*[float(x) for x in np.asarray(M).ravel()]))
