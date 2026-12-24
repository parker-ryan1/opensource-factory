"""Finds real overlaps between exact solids. A bounding box and a face-to-face mesh test pick the pairs that touch;
an exact boolean then gives the shared volume of each."""
from common import *
import Part
DEFLECTION = 0.05     # mm, mesh used only to pick pairs for the exact test
TOUCH = 0.05          # mm3, less than this counts as touching


class Clash:
    def __init__(self, d, log=None):
        self.d = d; self.s = {}; self.box = {}; self.cache = {}; self.exact = 0; self.errors = []
        for u in d.U.values():
            k = (u['v'], u['refl']); u['k'] = k
            if k in self.s: continue
            s = d.shape(*k); p, _ = s.tessellate(DEFLECTION); b = np.array([[q.x, q.y, q.z] for q in p])
            self.s[k] = s
            # corners of the part's own box are too loose once turned, so keep points spread over its surface
            self.box[k] = np.c_[b[np.unique(np.concatenate([np.argmax(b @ v) * np.ones(1, int) for v in DIRS]))], ].copy()
        self.vol = {k: s.Volume for k, s in self.s.items()}

    def boxes(self, T, names):
        lo, hi = [], []
        for n in names:
            p = self.box[self.d.U[n]['k']] @ T[n][:3, :3].T + T[n][:3, 3]; lo.append(p.min(0)); hi.append(p.max(0))
        return np.array(lo) - .3, np.array(hi) + .3

    def pairs(self, T, A, B=None):
        """Pairs whose boxes meet: A against B, or all pairs within A."""
        la, ha = self.boxes(T, A); lb, hb = (la, ha) if B is None else self.boxes(T, B)
        ok = ((la[:, None] <= hb[None]) & (lb[None] <= ha[:, None])).all(2)
        if B is None: ok = np.triu(ok, 1); B = A
        return [(A[i], B[j]) for i, j in zip(*np.nonzero(ok))]

    def shared(self, T, a, b, check=False):
        """Shared volume in mm3, 0 if they only touch. With check, also V(a) - V(a cut b), which must agree."""
        ka, kb = self.d.U[a]['k'], self.d.U[b]['k']; M = np.linalg.inv(T[a]) @ T[b]
        key = (ka, kb, tuple(np.round(M[:3].ravel(), 5)))
        if key in self.cache and not check: return self.cache[key]
        A = self.s[ka]; B = Part.Shape(self.s[kb]); B.Placement = placement(M) * B.Placement
        v = 0.; w = None; hit = self.near(A, B)
        inside = not hit and (self.inside(A, B) or self.inside(B, A))
        if hit or inside:
            self.exact += 1
            try:
                c = A.common(B); v = sum(abs(q.Volume) for q in c.Solids)
                if check: w = self.vol[ka] - sum(q.Volume for q in A.cut(B).Solids)
            except Exception as e: self.errors.append([a, b, str(e)]); v = float('nan')
        self.cache[key] = v
        return (v, w, hit or inside) if check else v

    @staticmethod
    def near(A, B, gap=0.02):
        """True if the surfaces come within gap. FreeCAD 26.3 raises an error, not an empty answer, when nothing is near.
        Every shape was meshed when it was loaded, so the error can only mean that; test_overlap.py checks a sample."""
        try: r = A.proximity(B, gap)
        except Part.OCCError: return False
        return bool(r[0]) or bool(r[1])

    @staticmethod
    def inside(A, B):
        """True if B, whose surface does not cross A, lies wholly within A."""
        p = B.Vertexes[0].Point
        return A.BoundBox.isInside(p) and any(s.isInside(p, 1e-4, False) for s in A.Solids)


_a = np.arange(400) + .5; _z = 1 - _a / 200; _t = np.pi * (1 + 5 ** .5) * _a
DIRS = np.c_[np.sqrt(1 - _z ** 2) * np.cos(_t), np.sqrt(1 - _z ** 2) * np.sin(_t), _z]
DIRS = np.r_[DIRS, np.eye(3), -np.eye(3)]
