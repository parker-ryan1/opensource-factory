"""Small finite element pipeline: FreeCAD solid -> Gmsh (10-node tetrahedra) -> CalculiX -> stress at the corners.
Uses the gmsh.exe and ccx.exe that come with FreeCAD."""
from common import *
import FreeCAD as App, Part, subprocess
BIN = os.path.dirname(sys.executable) if os.path.exists(os.path.join(os.path.dirname(sys.executable), 'ccx.exe')) else os.path.join(App.getHomePath(), 'bin')


def mesh(shape, h, work, name, curve=14, hmin=.5):
    f = f'{work}/{name}'; shape.exportBrep(f + '.brep')
    open(f + '.geo', 'w').write(f'''SetFactory("OpenCASCADE"); Merge "{name}.brep";
Mesh.MeshSizeMax={h}; Mesh.MeshSizeMin={hmin}; Mesh.MeshSizeFromCurvature={curve}; Mesh.MeshSizeExtendFromBoundary=1;
Mesh.ElementOrder=2; Mesh.HighOrderOptimize=1; Mesh.Algorithm3D=1; Mesh.MshFileVersion=2.2; Mesh.SaveAll=1;''')
    r = subprocess.run([BIN + '/gmsh.exe', name + '.geo', '-3', '-format', 'msh22', '-nt', '2', '-o', name + '.msh'], cwd=work, capture_output=True, text=True)
    if not os.path.exists(f + '.msh'): raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
    L = open(f + '.msh').read().split('\n'); i = L.index('$Nodes'); n = int(L[i + 1])
    a = np.array([l.split() for l in L[i + 2:i + 2 + n]], float); X = np.zeros((int(a[:, 0].max()) + 1, 3)); X[a[:, 0].astype(int)] = a[:, 1:]
    i = L.index('$Elements'); m = int(L[i + 1]); tri, tet = [], []
    for l in L[i + 2:i + 2 + m]:
        k = l.split(' ', 3)
        if k[1] == '9': tri.append(l.split()[-6:])
        elif k[1] == '11': tet.append(l.split()[-10:])
    tri, tet = np.array(tri, int), np.array(tet, int); tet[:, [8, 9]] = tet[:, [9, 8]]   # Gmsh and CalculiX number the last two edges the other way round
    straighten(X, tet); return X, tri, tet


def straighten(X, tet):
    """A curved element that folds over itself is made straight-sided, as CalculiX refuses it otherwise."""
    pts = [np.array(p, float) for p in ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))] + [np.where(np.arange(4) == i, .58541020, .13819660) for i in range(4)]
    E6 = [(0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3)]; dL = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1.]]); total = 0
    for _ in range(20):
        P = X[tet]; low = np.full(len(tet), np.inf); size = np.einsum('ij,ij->i', P[:, 1] - P[:, 0], np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]))
        for L in pts:
            dN = np.array([(4 * L[i] - 1) * dL[i] for i in range(4)] + [4 * (L[i] * dL[j] + L[j] * dL[i]) for i, j in E6]); low = np.minimum(low, np.linalg.det(np.einsum('eni,nj->eij', P, dN)) / size)
        bad = np.nonzero(low < .1)[0]
        if not len(bad): break
        total += len(bad)
        for k, (i, j) in enumerate(E6): X[tet[bad, 4 + k]] = (X[tet[bad, i]] + X[tet[bad, j]]) / 2
    if total: print('   straightened', total, 'curved elements', flush=True)


def volume(X, tet):
    p = X[tet[:, :4]]; return np.abs(np.einsum('ij,ij->i', p[:, 1] - p[:, 0], np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]))).sum() / 6


# choosing patches of surface by position --------------------------------------------------------------------------
def cyl(axis, at, r, lo=-1e9, hi=1e9, tol=.03):
    """On a cylinder of radius r round a line along 'x','y' or 'z' through at (the two other coordinates)."""
    k = 'xyz'.index(axis); o = [i for i in range(3) if i != k]
    return lambda P: (abs(np.hypot(P[:, o[0]] - at[0], P[:, o[1]] - at[1]) - r) < tol) & (P[:, k] > lo - tol) & (P[:, k] < hi + tol)
def pads(axis, value, centres, r, tol=.01):
    """On a flat face at axis=value, within r of any of the centres: the area that a screw head or nut clamps."""
    k = 'xyz'.index(axis); o = [i for i in range(3) if i != k]
    return lambda P: (abs(P[:, k] - value) < tol) & np.any([np.hypot(P[:, o[0]] - c[0], P[:, o[1]] - c[1]) < r for c in centres], 0)
def face(axis, value, tol=.01):
    k = 'xyz'.index(axis); return lambda P: abs(P[:, k] - value) < tol
def any_of(*f): return lambda P: np.any([g(P) for g in f], 0)
def ring(centre, d, count, start): return [(centre[0] + d / 2 * np.cos(np.radians(start + 360 * i / count)), centre[1] + d / 2 * np.sin(np.radians(start + 360 * i / count))) for i in range(count)]


def weights(X, tri, sel):
    """Area carried by each node of the patch: a flat 6-node triangle under even pressure loads its middle nodes only."""
    ok = sel(X[tri.ravel()]).reshape(tri.shape).all(1); t = tri[ok]
    if not len(t): raise ValueError('no surface found for a load or support')
    a = np.linalg.norm(np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]), axis=1) / 2; w = np.zeros(len(X))
    for c in (3, 4, 5): np.add.at(w, t[:, c], a / 3)
    return w, np.unique(t)


def spread(X, w, F, M, at):
    """Node forces over a patch with total force F and moment M about the point 'at', as a rigid pad would share them."""
    i = np.nonzero(w)[0]; wi = w[i] / w[i].sum(); c = wi @ X[i]; r = X[i] - c
    Mc = np.array(M, float) + np.cross(np.array(at, float) - c, F) if at is not None else np.array(M, float)
    J = np.eye(3) * (wi @ (r ** 2).sum(1)) - np.einsum('i,ij,ik->jk', wi, r, r); f = wi[:, None] * (np.array(F, float) + np.cross(np.linalg.solve(J, Mc), r))
    assert np.allclose(f.sum(0), F, atol=1e-6) and np.allclose(np.cross(r, f).sum(0), Mc, atol=1e-3); return i, f


def solve(X, tri, tet, fix, cases, work, name, E=71700, nu=.33, slide=None):
    """fix is held in all directions; slide = (patch, directions) is held only in those directions, like a bearing.
    cases: {name: [(patch, F, M, at), ...]}. Returns stresses {case: (node ids, S[n,6], U[n,3])}."""
    used = np.unique(tet); held = weights(X, tri, fix)[1]; touched = set(held.tolist())
    with open(f'{work}/{name}.inp', 'w') as o:
        o.write('*NODE,NSET=ALL\n'); o.writelines('%d,%.7g,%.7g,%.7g\n' % (i, *X[i]) for i in used)
        o.write('*ELEMENT,TYPE=C3D10,ELSET=E\n'); o.writelines('%d,%s\n' % (k + 1, ','.join(map(str, e))) for k, e in enumerate(tet))
        o.write(f'*MATERIAL,NAME=M\n*ELASTIC\n{E},{nu}\n*SOLID SECTION,ELSET=E,MATERIAL=M\n*NSET,NSET=FIX\n'); o.writelines('%d,\n' % i for i in held)
        o.write('*BOUNDARY\nFIX,1,3\n')
        if slide:
            n2 = np.setdiff1d(weights(X, tri, slide[0])[1], held); touched |= set(n2.tolist()); o.writelines('%d,%d,%d\n' % (i, k, k) for i in n2 for k in slide[1]); held = np.union1d(held, n2)
        for c, loads in cases.items():
            f = np.zeros_like(X)
            for sel, F, M, at in loads:
                w, n = weights(X, tri, sel); i, g = spread(X, w, F, M, at); f[i] += g; touched |= set(n.tolist())
            o.write('*STEP\n*STATIC\n*CLOAD,OP=NEW\n'); o.writelines('%d,%d,%.8g\n' % (i, k + 1, f[i, k]) for i in np.nonzero(f.any(1))[0] for k in range(3) if f[i, k])
            o.write('*NODE FILE\nU,RF\n*EL FILE\nS\n*END STEP\n')
    env = dict(os.environ, OMP_NUM_THREADS='4', CCX_NPROC_STIFFNESS='4'); frd = f'{work}/{name}.frd'
    if os.path.exists(frd): os.remove(frd)
    r = subprocess.run([BIN + '/ccx.exe', name], cwd=work, capture_output=True, text=True, env=env)
    if 'Job finished' not in r.stdout: raise RuntimeError(r.stdout[-1500:] + r.stderr[-500:])
    out = []; cur = None
    for l in open(frd):
        if l.startswith(' -4'): cur = l.split()[1]; rows = []
        elif l.startswith(' -1') and cur: rows.append([l[3:13]] + [l[13 + 12 * k:25 + 12 * k] for k in range({'DISP': 3, 'FORC': 3, 'STRESS': 6}.get(cur, 0))])
        elif l.startswith(' -3') and cur: out.append((cur, np.array(rows, float))); cur = None
    get = lambda q: [a for k, a in out if k == q]
    return {c: (s[:, 0].astype(int), s[:, 1:], u[:, 1:], rf[:, 1:]) for c, s, u, rf in zip(cases, get('STRESS'), get('DISP'), get('FORC'))}, np.array(sorted(touched)), held


def mises(S): return np.sqrt(.5 * ((S[:, 0] - S[:, 1]) ** 2 + (S[:, 1] - S[:, 2]) ** 2 + (S[:, 2] - S[:, 0]) ** 2) + 3 * (S[:, 3:] ** 2).sum(1))
