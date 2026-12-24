"""Rebuilds the 7-inch camera quad in FreeCAD from the sizes below. Run with FreeCAD's own Python:
  python.exe quad/freecad/build_quad.py
Writes quad.FCStd, and STEP and STL files for the printed parts. A plain camera and inspection frame: X is forward, z = 0 is the
middle of the arm tubes and the split between the two shells. Sizes are in mm. Change one here and run it again."""
import os,sys,json; from math import cos,sin,radians,sqrt
import FreeCAD as App,Part,MeshPart
V=App.Vector; HERE=os.path.dirname(os.path.abspath(__file__))
S=dict(arm_radius=160.,      # centre to motor
 half_length=65.,half_width=52.,diagonal=66.,wall=2.5,   # body
 tube_od=16.,tube_id=14.,tube_length=109.,tube_start=34.,tube_fit=.2,
 motor_d=33.5,motor_h=20.,motor_holes=19.,motor_screw=3.4,prop_d=177.8,prop_z=36.,prop_h=7.,
 stack_pitch=30.5,insert_hole=4.,nut_across=5.7,nut_slot=2.6,screw_hole=3.4,head_hole=6.4,leg_bottom=-48.)
ANG=[45,135,225,315]; R=S['arm_radius']; IN,SC,HD=S['insert_hole'],S['screw_hole'],S['head_hole']; TB=S['tube_od']+S['tube_fit']
u=lambda a:(cos(radians(a)),sin(radians(a)))
def P(a,r,l): c,s=u(a); return r*c-l*s,r*s+l*c
def box(a,b): return Part.makeBox(b[0]-a[0],b[1]-a[1],b[2]-a[2],V(*a))
def cyl(p,d,h,ax=(0,0,1)): return Part.makeCylinder(d/2,h,V(*p),V(*ax))
def prism(pts,z,h,a=0):
    w=Part.Face(Part.makePolygon([V(x,y,z) for x,y in pts+pts[:1]])).extrude(V(0,0,h)); a and w.rotate(V(),V(0,0,1),a); return w
def rect(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def octo(t=0):
    l,w,d=S['half_length']-t,S['half_width']-t,S['diagonal']-t; k=d*sqrt(2); return [(l,-(k-l)),(l,k-l),(k-w,w),(-(k-w),w),(-l,k-l),(-l,-(k-l)),(-(k-w),-w),(k-w,-w)]
def join(a,L): return a.multiFuse(L).removeSplitter()
def cut(a,L): return a.cut(Part.makeCompound(L)).removeSplitter()
def shell(z0,z1,i0,i1):
    s=cut(prism(octo(),z0,z1-z0),[prism(octo(S['wall']),i0,i1-i0)]); return join(s,[prism(rect(34,66,-16.5,16.5),z0,z1-z0,a) for a in ANG])
bores=[cyl((33*u(a)[0],33*u(a)[1],0),TB,34,(*u(a),0)) for a in ANG]; q=S['stack_pitch']/2; grid=[(x,y) for x in(-q,q) for y in(-q,q)]
CAM=(-15,15)   # camera mount screws
TRAY=[(x,y) for x in(-30,30) for y in(-10,10)]   # computer tray screws, M3x10 down through the floor into nuts
PI=[(x,y) for x in(-11.5,11.5) for y in(-29,29)]   # Raspberry Pi Zero holes
def lower():
    s=shell(-20,0,-17,0)
    s=join(s,[cyl((x,y,-17),8,6) for x,y in grid]+[cyl((57,y,-10),9,6.5,(1,0,0)) for y in CAM]
      +[box((57,y-4.5,-17),(63,y+4.5,-10)) for y in CAM])   # camera bosses run into the front wall and stand on the floor, so they print without support
    c=bores+[cyl((x,y,-17.4),IN,6.5) for x,y in grid]+[cyl((*P(a,50,l),-8),IN,8) for a in ANG for l in(-12.5,12.5)]+[cyl((*P(a,42,0),-16),IN,9) for a in ANG]
    c+=[box((-10,y-1.5,-21),(10,y+1.5,-16.5)) for y in(-8,0,8)]+[box((-8,-53,-6),(8,-49,1))]+[cyl((58.5,y,-10),IN,7.5,(1,0,0)) for y in CAM]+[cyl((x,y,-21),SC,5) for x,y in TRAY]; return cut(s,c)
def upper():
    s=join(shell(0,18,0,15),[cyl((-53.5,y,8),8,7.5) for y in(-9.5,9.5)]); c=list(bores)
    for a in ANG:
        for r,l in((50,-12.5),(50,12.5),(42,0)): c+=[cyl((*P(a,r,l),-1),SC,20),cyl((*P(a,r,l),11),HD,8)]
    c+=[box((-10,y-1.75,14),(10,y+1.75,19)) for y in(-36.5,36.5)]+[box((-66,-9,3),(-61,9,12)),box((-8,-53,-1),(8,-49,5))]+[cyl((-53.5,y,9.5),IN,9) for y in(-9.5,9.5)]; return cut(s,c)
def pod():   # drawn along +X, then turned. The tube lock screw ends in an M3 nut slid in from the side of the leg
    nw=S['nut_across']/2
    s=join(cyl((112,0,0),22.5,31,(1,0,0)),[prism(rect(112,R,-17.5,17.5),10,5),cyl((R,0,10),35,5)]+[prism(rect(118,R,l-1.75,l+1.75),-2,12.1) for l in(-15.75,15.75)]
      +[prism(rect(118,143,*sorted((g*8,g*15.75))),-2,12.1) for g in(-1,1)]
      +[Part.Face(Part.makePolygon([V(x,-3.5,z) for x,z in((114,-6),(140,-6),(131,S['leg_bottom']),(121,S['leg_bottom']),(114,-6))])).extrude(V(0,7,0))]); h=S['motor_holes']/2
    return cut(s,[cyl((111,0,0),TB,32.01,(1,0,0)),cyl((R,0,9),9,7),cyl((127,0,0),SC,16),cyl((127,0,12),HD,4),cyl((127,0,-15),SC,8),box((127-nw,-4,-10.6-S['nut_slot']),(127+nw,4,-10.6))]+[cyl((R+x,y,9),S['motor_screw'],7) for x in(-h,h) for y in(-h,h)])
def camera():
    s=box((65,-20,-15),(68,20,-5)); f=[box((65,min(g*11.35,g*14.35),-15),(88,max(g*11.35,g*14.35),7)) for g in(-1,1)]+[box((65,-14.35,7),(90,14.35,10))]
    return cut(join(s,f),[cyl((81,min(g*11.35,g*14.35)-.5,-4),2.2,4,(0,1,0)) for g in(-1,1)]+[cyl((64,y,-10),SC,30,(1,0,0)) for y in CAM]+[cyl((68,y,-10),HD,30,(1,0,0)) for y in CAM]+[cyl((x,0,6),2.3,5) for x in(70,85)]+[Part.makeCone(2.1,1.1,1.2,V(x,0,7)) for x in(70,85)])
def tray():   # fixed housing for the Raspberry Pi Zero, under the body. Print in plain PETG: carbon-filled plastic blocks its Wi-Fi
    s=cut(join(box((-20.5,-37,-38),(20.5,37,-20)),[box((-36,-15,-24),(36,15,-20))]),[box((-18.5,-35,-36),(18.5,35,-19))])
    s=join(s,[cyl((x,y,-37),5.5,5) for x,y in PI]); nw=S['nut_across']/2
    c=[cyl((x,y,-35.5),2.1,5) for x,y in PI]+[cyl((x,y,-25),SC,6) for x,y in TRAY]+[box((x-nw,y-nw,-24.1),(x+nw,y+nw,-21.4)) for x,y in TRAY]
    c+=[box((17,-9.5,-32),(22,9.5,-28))]+[box((x-1.25,-26,-39),(x+1.25,26,-35)) for x in(-6,0,6)]; return cut(s,c)   # camera ribbon slot at the front, cooling slots below
TILT=15   # AI camera looks this far down, which also keeps the propellers out of its picture
def eye():   # holds a Raspberry Pi Camera Module 3 on the shelf
    s=join(box((66,-14,10),(88,14,13)),[box((66,g*14-(2.5 if g>0 else 0),12),(78,g*14+(0 if g>0 else 2.5),20)) for g in(-1,1)]); p=box((76,-14,11),(79,14,39.5)); p.rotate(V(76,0,12),V(0,1,0),TILT); s=join(s,[p.common(box((60,-20,10),(100,20,45)))])
    c=[cyl((x,0,9),1.7,5) for x in(70,85)]
    for y in(-10.5,10.5):
        for z in(22,34.5): h=cyl((74,y,z),1.7,8,(1,0,0)); h.rotate(V(76,0,12),V(0,1,0),TILT); c.append(h)
    w=box((74,-8.5,14.5),(79.2,8.5,19.5)); w.rotate(V(76,0,12),V(0,1,0),TILT); return cut(s,c+[w])
def eye_camera():
    o=box((79.3,-12.5,15),(80.4,12.5,38.8)).fuse(box((80.4,-5.5,21.5),(89.5,5.5,32.5))); o.rotate(V(76,0,12),V(0,1,0),TILT); return o
def pi(): return cut(box((-15,-32.5,-32),(15,32.5,-30.6)).fuse(box((-14,-25,-30.6),(14,30,-26.6))),[cyl((x,y,-33),2.7,8) for x,y in PI])
def mast():
    s=join(box((-62,-13,18),(-50,13,21)),[box((-62,-6,18),(-56,6,58)),box((-73,-13,55),(-47,13,58)),box((-73,-13,58),(-71,13,61)),box((-49,-13,58),(-47,13,61))]); return cut(s,[cyl((-53.5,y,17),SC,5) for y in(-9.5,9.5)])
def tube():
    a=S['tube_start']; return cut(cyl((a,0,0),S['tube_od'],S['tube_length'],(1,0,0)),[cyl((a-1,0,0),S['tube_id'],S['tube_length']+2,(1,0,0))]+[cyl((r,0,-9),3.2,18) for r in(42,127)])
def motor(): return cyl((R,0,15),S['motor_d'],S['motor_h']).fuse(cyl((R,0,35),5,14))
def prop(): return cyl((R,0,S['prop_z']),S['prop_d'],S['prop_h']).cut(cyl((R,0,35),5.2,9))
def boards():
    z=lambda a,b,h:cut(box(a,b),[cyl((x,y,a[2]-1),4,h) for x,y in grid]); return dict(speed_controller=z((-22.8,-22,-11),(22.8,22,-3),10),flight_controller=z((-20.8,-19.7,-2.5),(20.8,19.7,5.3),9))
# name: (shape, printed?, colour, grams or None = from volume, density g/cm3 x fill)
PRINT=dict(lower_shell=(lower,(.16,.18,.2),1.29*.6),upper_shell=(upper,(.16,.18,.2),1.29*.6),motor_pod=(pod,(.95,.45,.1),1.2*.74),camera_mount=(camera,(.95,.45,.1),1.29*.82),gps_mast=(mast,(.95,.45,.1),1.29*.82),computer_tray=(tray,(.95,.45,.1),1.27*.85),eye_mount=(eye,(.95,.45,.1),1.27*.85))
def parts():
    """[(name, kind, shape in place, colour, grams)]"""
    o=[]; turn=lambda s,a:(lambda t:(t.rotate(V(),V(0,0,1),a),t)[1])(s.copy())
    for k,(f,c,d) in PRINT.items():
        s=f(); g=s.Volume/1000*d
        for n,a in([(f'{k}_{i+1}',a) for i,a in enumerate(ANG)] if k=='motor_pod' else [(k,0)]): o.append((n,k,turn(s,a),c,g))
    for k,s,c,g in(('arm_tube',tube(),(.08,.08,.09),None),('motor',motor(),(.6,.62,.65),48.),('propeller',prop(),(.4,.7,.95),8.)):
        for i,a in enumerate(ANG): o.append((f'{k}_{i+1}',k,turn(s,a),c,g or s.Volume/1000*1.58))
    for k,s in boards().items(): o.append((k,k,s,(.05,.35,.2),18.))
    for k,a,b,c,g in(('battery',(-37.5,-33,18.2),(37.5,33,63.2),(.2,.3,.7),450.),('gps',(-70.5,-10.5,58),(-49.5,10.5,66),(.8,.8,.8),7.7),('fpv_camera',(71,-9.5,-13.5),(93,9.5,5.5),(.1,.1,.1),12.)): o.append((k,k,box(a,b),c,g))
    o+=[('raspberry_pi','raspberry_pi',pi(),(.1,.45,.2),11.),('eye_camera','eye_camera',eye_camera(),(.1,.4,.2),4.)]
    return o
if __name__=='__main__':
    D=App.newDocument('CameraQuad'); t=D.addObject('Spreadsheet::Sheet','Sizes'); t.set('A1','Size (set in build_quad.py)'); t.set('B1','mm')
    for i,(k,v) in enumerate(S.items()): t.set(f'A{i+2}',k); t.set(f'B{i+2}',str(v))
    G={k:D.addObject('App::DocumentObjectGroup',k) for k in('Printed_parts','Bought_parts')}
    for n,k,s,c,g in parts():
        f=D.addObject('Part::Feature',n); f.Shape=s; G['Printed_parts' if k in PRINT else 'Bought_parts'].addObject(f)
        if f.ViewObject: f.ViewObject.ShapeColor=c; f.ViewObject.Transparency=70 if k=='propeller' else 0
    D.recompute(); D.saveAs(HERE+'/quad.FCStd')
    for d in('step','stl'): os.makedirs(f'{HERE}/{d}',exist_ok=True)
    UP=dict(lower_shell=(0,),upper_shell=(180,),motor_pod=(180,),camera_mount=(0,),gps_mast=(0,),computer_tray=(0,),eye_mount=(0,))
    for k,(f,c,d) in PRINT.items():
        s=f(); s.exportStep(f'{HERE}/step/{k}.step'); s.rotate(V(),V(1,0,0),UP[k][0]); b=s.BoundBox; s.translate(V(-b.Center.x,-b.Center.y,-b.ZMin)); MeshPart.meshFromShape(Shape=s,LinearDeflection=.05,AngularDeflection=.2).write(f'{HERE}/stl/{k}.stl')
        print('%-13s %d solid, valid %s, %.1f cm3, %.1f g, prints %.0f x %.0f x %.0f mm'%(k,len(s.Solids),s.isValid(),s.Volume/1000,s.Volume/1000*d,b.XLength,b.YLength,b.ZLength))
