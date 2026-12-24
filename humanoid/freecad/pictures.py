"""Pictures of the robot straight from the exact solids, drawn off screen with the VTK that comes with FreeCAD.
FreeCAD's python.exe pictures.py EXPORT"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from test_motion import POSES
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray

d = Design(args()[0]); OUT = HERE + '/pictures'; os.makedirs(OUT, exist_ok=True); poly = {}
def data(k):
    if k not in poly:
        p, t = d.shape(*k).tessellate(.2); p = np.array([[q.x, q.y, q.z] for q in p]); t = np.array(t); m = vtk.vtkPolyData(); v = vtk.vtkPoints(); v.SetData(numpy_to_vtk(p, deep=1)); m.SetPoints(v)
        c = vtk.vtkCellArray(); c.SetCells(len(t), numpy_to_vtkIdTypeArray(np.c_[np.full(len(t), 3), t].ravel().astype(np.int64), deep=1)); m.SetPolys(c)
        n = vtk.vtkPolyDataNormals(); n.SetInputData(m); n.SetFeatureAngle(30); n.SplittingOn(); n.Update(); poly[k] = n.GetOutput()
    return poly[k]
def colour(h): return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
COVERS = ('cover', 'dome', 'band', 'sleeve', 'belt', 'guard', 'cap.', 'chest_low', 'chest_line', 'visor', 'hand_back', 'head_side')
def draw(file, pose, view, size=(900, 1300), covers=True, zoom=1.25, only=None, colours=None):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1); T = d.poses(pose)
    for n, u in d.U.items():
        if not covers and any(c in u['part'] for c in COVERS) or only and not only(n): continue
        m = vtk.vtkPolyDataMapper(); m.SetInputData(data((u['v'], u['refl']))); m.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(m)
        M = vtk.vtkMatrix4x4(); [M.SetElement(i, j, T[n][i, j]) for i in range(4) for j in range(4)]; a.SetUserMatrix(M)
        a.GetProperty().SetColor(*(colours or (lambda n, c: c))(n, colour(d.info[u['v']]['color']))); a.GetProperty().SetSpecular(.25); a.GetProperty().SetSpecularPower(25); a.GetProperty().SetAmbient(.18); ren.AddActor(a)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(8); w.AddRenderer(ren)
    c = ren.GetActiveCamera(); b = ren.ComputeVisiblePropBounds(); f = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    c.SetFocalPoint(*f); c.SetPosition(*[f[i] + view[i] * 4000 for i in range(3)]); c.SetViewUp(0, 0, 1); ren.ResetCamera(); c.Zoom(zoom); w.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); p = vtk.vtkPNGWriter(); p.SetFileName(f'{OUT}/{file}.png'); p.SetInputConnection(g.GetOutputPort()); p.Write(); print(file, flush=True)
F = (.55, -1, .3)
if __name__ == '__main__':
    draw('robot', {}, F); draw('robot_back', {}, (-.6, 1, .3)); draw('mechanism_without_covers', {}, F, covers=False)
    for k, f in (('deep squat, knees 100', 'pose_deep_squat'), ('step', 'pose_step'), ('reach down, bent hips and knees', 'pose_reach_down'), ('arms up', 'pose_arms_up'), ('carry a tote', 'pose_carry')): draw(f, POSES[k], (1, -.55, .25))
    red = lambda a: lambda n, c: (.85, .15, .1) if n.startswith(a) else c
    draw('fault_hip_roll_40', {'leg_l.hip_roll': -40}, (.35, -1, .15), only=lambda n: n.startswith(('leg_l', 'arm_l', 'pelvis')), colours=red('arm_l.hand'))
    draw('fault_wrist_bend_50', {'arm_l.wrist_bend': 50}, (.35, -1, .15), only=lambda n: n.startswith(('leg_l', 'arm_l', 'pelvis')), colours=red('arm_l.hand'))
    draw('calf_linkage', {'leg_l.ankle_pitch': -20, 'leg_l.ankle_roll': 10}, (.9, 1, .3), only=lambda n: n.startswith('leg_l') and any(k in n for k in ('shin_out', 'shin_in', 'calf', 'crank', 'rod', 'ankle', 'foot')) and 'cover' not in n)
