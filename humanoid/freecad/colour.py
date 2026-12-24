"""Adds colours and joint symbols to humanoid.FCStd, which need FreeCAD's window code. No window is shown.
FreeCAD's python.exe colour.py [FILE.FCStd]"""
import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import FreeCAD as App, FreeCADGui as Gui
Gui.showMainWindow(); import JointObject
f = os.path.abspath(args()[0] if args() else HERE + '/humanoid.FCStd'); doc = App.openDocument(f); n = 0
for o in doc.Objects:
    v = o.ViewObject
    if v is None: continue
    if o.TypeId == 'Part::Feature':
        c = tuple(int(o.DesignColor[i:i + 2], 16) / 255 for i in (1, 3, 5)); a = v.ShapeAppearance[0]; a.DiffuseColor = c; v.ShapeAppearance = (a,); v.Visibility = False; n += 1
    elif hasattr(o, 'JointType'): JointObject.ViewProviderJoint(v); v.Visibility = False
    elif hasattr(o, 'ObjectToGround'): JointObject.ViewProviderGroundedJoint(v); v.Visibility = False
    elif o.TypeId in ('App::Part', 'App::Link', 'Assembly::AssemblyObject'): v.Visibility = True
doc.save(); print(n, 'shapes coloured, errors:', [o.Label for o in doc.Objects if not o.isValid()], '%.1f MB' % (os.path.getsize(f) / 1e6))
sys.stdout.flush(); os._exit(0)
