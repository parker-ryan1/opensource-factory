"""Pictures of the camera quad straight from the exact solids, drawn off screen with the VTK that comes with FreeCAD.
  python.exe quad/freecad/pictures.py"""
from build_quad import *; import numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
OUT=HERE+'/pictures'; os.makedirs(OUT,exist_ok=True)
def draw(file,items,view,size=(1300,900),zoom=1.35):
    ren=vtk.vtkRenderer(); ren.SetBackground(1,1,1)
    for s,c,o in items:
        p,t=s.tessellate(.1); p=np.array([list(q) for q in p]); t=np.array(t); m=vtk.vtkPolyData(); v=vtk.vtkPoints(); v.SetData(numpy_to_vtk(p,deep=1)); m.SetPoints(v)
        k=vtk.vtkCellArray(); k.SetCells(len(t),numpy_to_vtkIdTypeArray(np.c_[np.full(len(t),3),t].ravel().astype(np.int64),deep=1)); m.SetPolys(k)
        n=vtk.vtkPolyDataNormals(); n.SetInputData(m); n.SetFeatureAngle(30); n.SplittingOn(); g=vtk.vtkPolyDataMapper(); g.SetInputConnection(n.GetOutputPort()); g.ScalarVisibilityOff()
        a=vtk.vtkActor(); a.SetMapper(g); q=a.GetProperty(); q.SetColor(*c); q.SetOpacity(o); q.SetSpecular(.25); q.SetSpecularPower(25); q.SetAmbient(.2); ren.AddActor(a)
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(*size); w.AddRenderer(ren); c=ren.GetActiveCamera(); b=ren.ComputeVisiblePropBounds(); f=[(b[i]+b[i+1])/2 for i in(0,2,4)]
    c.SetFocalPoint(*f); c.SetPosition(*[f[i]+view[i]*1500 for i in range(3)]); c.SetViewUp(0,0,1); ren.ResetCamera(); c.Zoom(zoom); w.Render()
    g=vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); p=vtk.vtkPNGWriter(); p.SetFileName(f'{OUT}/{file}.png'); p.SetInputConnection(g.GetOutputPort()); p.Write(); print(file,flush=True)
LIFT=dict(gps=95,gps_mast=80,battery=70,upper_shell=40,flight_controller=22,speed_controller=8,motor=45,propeller=70,motor_pod=0,arm_tube=0,camera_mount=0,fpv_camera=0,hd_camera=0,lower_shell=-35,computer_tray=-110,raspberry_pi=-75,eye_mount=25,eye_camera=30)
OUTWARD=dict(motor=60,propeller=60,motor_pod=60,arm_tube=28)
if __name__=='__main__':
    A=parts(); dark=lambda c:tuple(max(x,.33) for x in c)
    look=lambda k,c:((.1,.6,.5) if k in('fpv_camera','eye_camera') else dark(c),   # cameras in green so they can be seen
        .16 if k=='propeller' else 1)
    draw('quad',[(s,*look(k,c)) for n,k,s,c,g in A],(1,-.45,.5),zoom=1.6)
    E=[]
    for n,k,s,c,g in A:
        s=s.copy(); o=OUTWARD.get(k,0); a=ANG[int(n[-1])-1] if o else 0; s.translate(V(o*u(a)[0]+(35 if k in('camera_mount','eye_mount') else 65 if k in('fpv_camera','eye_camera') else 0),o*u(a)[1],LIFT[k])); E.append((s,*look(k,c)))
    draw('parts_apart',E,(1,-.45,.5),zoom=1.6)
    B=[]; x=0
    for k,r in(('lower_shell',0),('upper_shell',180),('motor_pod',180),('camera_mount',0),('gps_mast',0),('computer_tray',0),('eye_mount',0)):
        s=PRINT[k][0](); s.rotate(V(),V(1,0,0),r); b=s.BoundBox; s.translate(V(x-b.XMin,-b.Center.y,-b.ZMin)); x+=b.XLength+22; B.append((s,dark(PRINT[k][1]),1))
    draw('printed_parts',B,(.25,-1,.75),size=(1500,650),zoom=1.7)
