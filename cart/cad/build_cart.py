"""Shelf-lifting robot CAD. python cart/cad/build_cart.py, then see build.sh. Printed parts are C01..C18, everything else is bought."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..']
from sclib import *; from cart_layout import *
D=Doc(); Xa=(1,0,0); Ya=(0,1,0); AZ=WHEEL_D/2
def by(b,s,x0,x1,y0,y1,z0,z1,k="join"): D.box(b,(x0,min(s*y0,s*y1),z0),(x1,max(s*y0,s*y1),z1),k)
def cy(b,s,x,y0,y1,z,d,k="cut"): D.cyl(b,(x,min(s*y0,s*y1),z),d,abs(y1-y0),k,Ya)
def hole(b,x,y,z0,z1,d): D.cyl(b,(x,y,z0),d,z1-z0,"cut")
# 2020 extrusion, simplified to a bar with four slots
def bar(b,lo,hi,ax):
    D.box(b,lo,hi); o=1-ax; mid=(lo[o]+hi[o])/2; zc=(lo[2]+hi[2])/2
    def sl(a0,a1,z0,z1): p=[0,0,z0]; q=[0,0,z1]; p[ax],q[ax]=lo[ax]-1,hi[ax]+1; p[o],q[o]=mid+a0,mid+a1; D.box(b,p,q,"cut")
    sl(4,11,zc-3,zc+3); sl(-11,-4,zc-3,zc+3); sl(-3,3,zc+4,zc+11); sl(-3,3,zc-11,zc-4)
R0,R1=RAIL_Y-10,RAIL_Y+10
for s,n in((1,'L'),(-1,'R')): bar(f"RAIL_{n}",(-RAIL_L/2,min(s*R0,s*R1),RAIL_Z),(RAIL_L/2,max(s*R0,s*R1),RAIL_Z+20),0)
for s,n in((1,'F'),(-1,'B')): bar(f"CROSS_{n}",(s*CASTER_X-10,-R0,RAIL_Z),(s*CASTER_X+10,R0,RAIL_Z+20),1)
# C01 drive pod: motor plate, coupling space and two bearings in one piece, so the shafts line up
for s,n in((1,'L'),(-1,'R')):
    b=f"C01_{n}"; by(b,s,-30,30,73,143,28,82); by(b,s,-13,13,78,111,27,64,"cut")              # coupling space, open underneath
    cy(b,s,0,72,79,AZ,13); cy(b,s,0,136,144,AZ,22.1); cy(b,s,0,110,118,AZ,22.1); cy(b,s,0,117,137,AZ,14)
    for k in range(6):
        a=radians(60*k+30); cy(b,s,15.5*cos(a),72,79,AZ+7+15.5*sin(a),3.4)                    # motor screws; shaft sits 7 mm off the motor's centre
    for x in(-22,22): hole(b,x,s*RAIL_Y,27,83,5.5); hole(b,x,s*RAIL_Y,27,70,10)
    m=f"MOTOR_{n}"; cy(m,s,0,3,73,AZ+7,37,"join"); cy(m,s,0,73,79,AZ,12,"join"); cy(m,s,0,79,89,AZ,6,"join")
    c=f"COUPLING_{n}"; cy(c,s,0,79.5,109.5,AZ,20,"join"); cy(c,s,0,79,94,AZ,6); cy(c,s,0,94,110,AZ,8)
    q=f"AXLE_{n}"; cy(q,s,0,98,170,AZ,8,"join")
    for i,(y0,y1) in enumerate(((111,118),(136,143))): g=f"BRG_{n}{i}"; cy(g,s,0,y0,y1,AZ,22,"join"); cy(g,s,0,y0-1,y1+1,AZ,8)
    # C02 wheel, C03 soft tyre, bought 8 mm flange hub on the outer face
    w=f"C02_{n}"; y0=WHEEL_Y-WHEEL_W/2; y1=WHEEL_Y+WHEEL_W/2; cy(w,s,0,y0,y1,AZ,95,"join")
    for a0,a1 in((y0-1,y0+3),(y1-3,y1+1)): pass
    cy(w,s,0,y0-1,y1+1,AZ,12.4); cy(w,s,0,y1-2.5,y1+1,AZ,24)
    for k in range(4): a=radians(90*k+45); cy(w,s,8*cos(a),y0-1,y1+1,AZ+8*sin(a),3.4)
    for k in range(6): a=radians(60*k); cy(w,s,30*cos(a),y0-1,y1+1,AZ+30*sin(a),20)
    t=f"C03_{n}"; cy(t,s,0,y0,y1,AZ,WHEEL_D,"join"); cy(t,s,0,y0-1,y1+1,AZ,95)
    h=f"HUB_{n}"; cy(h,s,0,y1-2.4,y1-.4,AZ,22,"join"); cy(h,s,0,y1-12.4,y1-2.4,AZ,12,"join"); cy(h,s,0,y0,y1+1,AZ,8)
    for k in range(4): a=radians(90*k+45); cy(h,s,8*cos(a),y1-3,y1,AZ+8*sin(a),3)
# C04 trays between the rails: battery in front, electronics behind (same part)
for s,n in((1,'F'),(-1,'B')):
    b=f"C04_{n}"; x0,x1=sorted((s*31,s*134)); D.box(b,(x0,-106.5,20),(x1,106.5,100)); D.box(b,(x0+3,-103.5,23),(x1-3,103.5,101),"cut")
    D.box(b,(x0-1,-103.5,62),(x1+1,103.5,101),"cut")                                          # end walls stay low, side walls reach the rails
    xc=(x0+x1)/2
    for y in(-1,1):
        for x in(xc-35,xc+35): cy(b,y,x,103,107,92,5.5)
    for y in(-82,82): D.box(b,(xc-30,y-3,19),(xc+30,y+3,24),"cut")                            # strap and cable slots
    for x in(LINE_X-xc if s>0 else xc+LINE_X,):
        for y in(-37,37): hole(b,xc+s*abs(LINE_X-abs(xc)),y,19,24,2.8)
D.box("BATTERY",(36,-75.5,23),(130,75.5,88))
# C05 line sensor holder under the front tray
D.box("C05",(LINE_X-10,-42,16.5),(LINE_X+10,42,20)); hole("C05",LINE_X,-37,16,21,3.4); hole("C05",LINE_X,37,16,21,3.4)
for y in(-28,28): D.cyl("C05",(LINE_X,y,14.5),6,2.5); hole("C05",LINE_X,y,14,21,1.8)
D.box("LINE_BOARD",(LINE_X-9,-32,LINE_Z+1),(LINE_X+9,32,LINE_Z+2.5)); [hole("LINE_BOARD",LINE_X,y,12,16,2.2) for y in(-28,28)]
# C06 lift deck: one piece, so the four screws and the centre guide line up. Bearings drop in from above and carry the load
b="C06"; D.box(b,(-133,-124,102),(115,124,108)); SC=[(a*SCREW,c*SCREW) for a in(1,-1) for c in(1,-1)]
for x,y in SC: D.cyl(b,(x,y,97),30,11)
D.cyl(b,(0,0,97),72,27); D.cyl(b,(0,0,96),60,29,"cut")
for x,y in SC: D.cyl(b,(x,y,101),22.1,8,"cut"); D.cyl(b,(x,y,96),14,8,"cut")
D.cyl(b,(-110,0,101),23,8,"cut")
for a in(-15.5,15.5):
    for c in(-15.5,15.5): D.box(b,(-110+a-3.7,c-1.7,101),(-110+a+3.7,c+1.7,109),"cut")        # slots: slide the motor to tighten the belt
for x in(-90,-45,45,90):
    if abs(x)!=45:
        for y in(-117,117): hole(b,x,y,101,109,5.5)
D.box("LIFT_MOTOR",(-131,-21,54),(-89,21,102)); D.cyl("LIFT_MOTOR",(-110,0,102),22,2); D.cyl("LIFT_MOTOR",(-110,0,104),5,20)
for i,(x,y) in enumerate(SC):
    D.cyl(f"SCREW_{i}",(x,y,96),8,60); g=f"LBRG_{i}"; D.cyl(g,(x,y,101),22,7); D.cyl(g,(x,y,100),8,9,"cut")
    p=f"PULLEY_{i}"; D.cyl(p,(x,y,108),16,16); D.cyl(p,(x,y,107),8,18,"cut")
    n=f"NUT_{i}"; D.cyl(n,(x,y,124.5),22,3.5); D.cyl(n,(x,y,128),10,10); D.cyl(n,(x,y,124),8,15,"cut")
D.cyl("PULLEY_M",(-110,0,108),16,16); D.cyl("PULLEY_M",(-110,0,107),5,18,"cut")
# C19 stands on the deck and holds the lift switch: the plate presses it in the last half millimetre of travel down. Slots allow 3 mm of adjustment
def c19(cx,cy):
    b="C19"; D.box(b,(cx-14,cy-11,108),(cx+14,cy+11,112)); D.box(b,(cx-14,cy-1,112),(cx+14,cy+3,146)); [D.box(b,(cx+q*12-2,cy-11,112),(cx+q*12+2,cy-1,124)) for q in(-1,1)]
    for x in(-9,9): D.cyl(b,(cx+x*.78,cy-6,107),3.4,6,"cut"); D.cyl("C06",(cx+x*.78,cy-6,101),2.8,8,"cut")
    for x in(-4.75,4.75): D.box(b,(cx+x-1.2,cy-2,134.5),(cx+x+1.2,cy+4,140.5),"cut")
    D.box("LIFTSWITCH",(cx-10,cy+3,136),(cx+10,cy+9.4,146.2)); D.box("LIFTSWITCH",(cx-3,cy+5,146.2),(cx,cy+7.5,147.9))
c19(0,-100)                                                             # clear of the belt, which runs between the screws at y = -75
# C08 lift plate: round top and four nut bosses, prints top face down. C17 guide tube slides in the deck, four C18 cones pull the shelf square and central, up to 15 mm out
b="C08"; D.cyl(b,(0,0,PLATE_TOP-12),PLATE_D,12)
for x,y in SC: D.cyl(b,(x,y,128),30,21)
for x,y in SC:
    D.cyl(b,(x,y,127),10.4,12,"cut"); D.cyl(b,(x,y,138),9.4,PLATE_TOP-2-138,"cut")
    for k in range(4): a=radians(90*k); D.cyl(b,(x+8*cos(a),y+8*sin(a),127),2.8,12,"cut")
for k in range(8):
    a=radians(45*k+22.5); D.cyl(b,(105*cos(a),105*sin(a),PLATE_TOP-1.5),20.5,3,"cut")                 # recesses for stick-on rubber pads
D.cyl("C17",(0,0,80),59.4,PLATE_TOP-12-80); D.cyl("C17",(0,0,79),50,PLATE_TOP-12-6-79,"cut")
def cone(b,x,y,pts,k="join"):
    nm=f"sk_{b}_{D.n}"; D.cmd("sketch.create",plane={"origin":[x,y,0],"x_dir":[1,0,0],"y_dir":[0,0,1]},name=nm); D.cmd("sketch.line",points=[list(p) for p in pts],closed=True); D.cmd("sketch.finish")
    D.cmd("solid.revolve",sketch=nm,axis={"origin":[x,y,0],"dir":[0,0,1]},angle="360 deg",**D._op(b,k))
CO=[(CONE_R*cos(radians(90*k)),CONE_R*sin(radians(90*k))) for k in range(4)]
for k,(x,y) in enumerate(CO):
    q=f"C18_{k}"; cone(q,x,y,[(0,PLATE_TOP),(30,PLATE_TOP),(16,PLATE_TOP+7),(0,PLATE_TOP+7)]); hole(q,x,y,PLATE_TOP-1,PLATE_TOP+5,3.4); hole(b,x,y,PLATE_TOP-13,PLATE_TOP+1,4.4)
for k in range(4):
    x,y=15*cos(radians(90*k+45)),15*sin(radians(90*k+45))
    for q in("C17","C08"): hole(q,x,y,130,PLATE_TOP+1,4.4)
    hole("C08",x,y,PLATE_TOP-5,PLATE_TOP+1,8.4)
# casters and C07 spacers. Printed thickness sets the caster gap to the floor
top=CASTER_GAP+CASTER_H
for s,n in((1,'F'),(-1,'B')):
    x=s*CASTER_X; b=f"C07_{n}"; D.box(b,(x-25,-52,top),(x+25,52,RAIL_Z))
    for y in(-44,44): hole(b,x,y,top-1,RAIL_Z+1,5.5)
    for u in(-16,16):
        for y in(-22.5,22.5): hole(b,x+u,y,top-1,RAIL_Z+1,4.2)
    c=f"CASTER_{n}"; D.box(c,(x-25,-31,top-3),(x+25,31,top)); D.cyl(c,(x,0,top-14),34,12); D.box(c,(x-30,-14,CASTER_GAP+20),(x+8,-11,top-12)); D.box(c,(x-30,11,CASTER_GAP+20),(x+8,14,top-12)); D.cyl(c,(x-20,-10,CASTER_GAP+25),50,20,"join",Ya); D.cyl(c,(x-20,-14,CASTER_GAP+25),8,28,"join",Ya)
    for u in(-16,16):
        for y in(-22.5,22.5): hole(c,x+u,y,top-4,top+1,5)
# C09 end plates on the rail ends, C10 bumper halves on two spring-loaded M4 bolts
def rounded(x1,y1,r,n=10,x0=0.,y0=0.): return [(x0,y0),(x1,y0)]+[(x1-r+r*cos(radians(90*i/n)),y1-r+r*sin(radians(90*i/n))) for i in range(n+1)]+[(x0,y1)]
for s,n in((1,'F'),(-1,'B')):
    q=lambda a,c:sorted((s*a,s*c)); xb=lambda b,a,c,y0,y1,z0,z1,k="join":D.box(b,(q(a,c)[0],y0,z0),(q(a,c)[1],y1,z1),k); xc=lambda b,a,c,y,z,d,k="cut":D.cyl(b,(q(a,c)[0],y,z),d,abs(c-a),k,Xa)
    b=f"C09_{n}"; xb(b,240,245.5,-125,125,34,112 if s>0 else 102)
    for y in(-117,117): xc(b,239,247,y,92,5.5); xc(b,239,247,y,92,5.5)
    for y in(-100,100): xc(b,239,247,y,55,4.3)
    for y in(-60,60):
        for e in(-4.75,4.75): xc(b,239,247,y+e,55,2.4)
    xb(b,239,247,-33,33,33,62,"cut")
    if s>0:
        xb(b,214,240,-125,125,108,112)
        for y in(-105,0,105): D.cyl(b,(227,y,107),3.4,6,"cut")
    for h in(1,-1):
        m=f"C10_{n}{'L' if h>0 else 'R'}"
        out=[(s*x,h*y) for x,y in rounded(274,BODY_Y,CORNER)]; inn=[(s*x,h*y) for x,y in rounded(260,BODY_Y-14,CORNER-14,x0=-5,y0=-5)]
        D.poly(m,out,37,36); D.poly(m,inn,36,38,"cut"); D.box(m,(min(0,s*248),-190,36),(max(0,s*248),190,74),"cut")
        lap=(q(259,275)[0],0 if h>0 else -20,36 if h>0 else 55.1),(q(259,275)[1],20 if h>0 else 0,54.9 if h>0 else 74)
        D.box(m,*lap,"cut"); xb(m,260,274,(-20 if h>0 else 0),(0 if h>0 else 20),(55.1 if h>0 else 37),(73 if h>0 else 54.9))
        xc(m,259,275,h*100,55,4.6); xc(m,268,275,h*100,55,9)
        for y in(-10,10): D.cyl(m,(s*267,y,36),3.4,38,"cut")
    for y in(-60,60): xb(f"SWITCH_{n}{'R' if y<0 else 'L'}",249.5,258,y-10,y+10,50,60)
# C11 distance sensor holders: one centre bolt lets the outer two point 10 degrees outward; faces tip up 3 degrees
for y,a,n in((-105,-10,'R'),(0,0,'C'),(105,10,'L')):
    b=f"C11_{n}"; xd=(cos(radians(a)),sin(radians(a))); D.vpoly(b,[(-9,112),(9,112),(7.7,136),(-9,136)],(227,y,0),xd,30); D.vpoly(b,[(-10,117),(5,117),(4,137),(-10,137)],(227,y,0),xd,24,"cut"); D.cyl(b,(227,y,111),3.4,8,"cut")
    t=radians(3); D.cyl(b,(227-2*xd[0],y-2*xd[1],125),10,18,"cut",(xd[0]*cos(t),xd[1]*cos(t),sin(t)))
# C12 / C13 body shell in quarters, print top face down
for s,h,b in((1,1,'C12_FL'),(-1,-1,'C12_BR'),(1,-1,'C13_FR'),(-1,1,'C13_BL')):
    m=lambda P:[(s*x,h*y) for x,y in P]; g=.15; O=lambda e:m(rounded(BODY_X-e,BODY_Y-e,CORNER-e,x0=g,y0=g))
    D.poly(b,O(0),32,107); D.poly(b,O(1.2),139,2); D.poly(b,O(3),141,2)
    D.poly(b,m(rounded(BODY_X-3.2,BODY_Y-3.2,CORNER-3.2,x0=-2,y0=-2)),31,109,"cut"); D.cyl(b,(0,0,130),226,20,"cut")
    for x in(150,195): D.box(b,(min(s*(x-8),s*(x+8)),min(h*107,h*127),102.2),(max(s*(x-8),s*(x+8)),max(h*107,h*127),141)); hole(b,s*x,h*117,101,145,5.5); hole(b,s*x,h*117,112,145,10)
    if h>0: D.box(b,(min(s*140,s*205),-14,136.8),(max(s*140,s*205),14,140)); [hole(b,s*x,-8,135,145,3.4) for x in(150,195)]   # tab that ties left and right
    else: [hole(b,s*x,-8,135,145,3.4) for x in(150,195)]; D.box(b,(min(s*138,s*207),-15,136),(max(s*138,s*207),1,140.1),"cut")
    if s>0:
        D.box(b,(240,min(h*88,h*126),116),(252,max(h*88,h*126),134),"cut"); D.box(b,(240,-14,116),(252,14,134),"cut"); D.box(b,(240,min(h*24,h*78),121),(252,max(h*24,h*78),127),"cut")
    else:
        D.cyl(b,(-252,0,120),22.4,14,"cut",Xa); D.cyl(b,(-252,h*50,120),16.2 if h>0 else 12.2,14,"cut",Xa)
D.cyl("ESTOP",(-275,0,120),38,25.9,"new",Xa); D.cyl("ESTOP",(-250,0,120),22,42,"join",Xa)
# C14 electronics plate in the back tray, slotted so any board fits
b="C14"; D.box(b,(-129,-101,26),(-36,60,29))
for x,y in((-124,-96),(-41,-96),(-124,55),(-41,55)): D.cyl(b,(x,y,23),8,4); hole(b,x,y,22,30,3.4)
for x in(-120,-100,-80,-60,-45):
    for y in range(-80,50,20): D.box(b,(x-1.75,y-6,25),(x+1.75,y+6,30),"cut")
# the shelf: 2020 frame, C15 lifting pad, C16 feet
S0=SHELF-LEG
for a in(1,-1):
    for c in(1,-1):
        n='FB'[a<0]+'LR'[c<0]; lo=(min(a*S0,a*SHELF),min(c*S0,c*SHELF)); D.box(f"LEG_{n}",(*lo,8),(lo[0]+20,lo[1]+20,LEG_TOP)); [D.box(f"LEG_{n}",(lo[0]+u0,lo[1]+v0,7),(lo[0]+u1,lo[1]+v1,LEG_TOP+1),"cut") for u0,u1,v0,v1 in((7,13,-1,5),(7,13,15,21),(-1,5,7,13),(15,21,7,13))]
        f=f"C16_{n}"; D.cyl(f,(lo[0]+10,lo[1]+10,0),30,8); hole(f,lo[0]+10,lo[1]+10,-1,9,5.5); hole(f,lo[0]+10,lo[1]+10,-1,5,10)
for i,z in enumerate(LEVELS):
    for a in(1,-1): bar(f"SHX_{i}{'LR'[a<0]}",(-S0,min(a*S0,a*SHELF),z),(S0,max(a*S0,a*SHELF),z+20),0); bar(f"SHY_{i}{'FB'[a<0]}",(min(a*S0,a*SHELF),-S0,z),(max(a*S0,a*SHELF),S0,z+20),1)
    p=f"PANEL_{i}"; D.box(p,(-SHELF,-SHELF,z+20),(SHELF,SHELF,z+26))
    for a in(1,-1):
        for c in(1,-1): D.box(p,(min(a*(S0-.5),a*245),min(c*(S0-.5),c*245),z+19),(max(a*(S0-.5),a*245),max(c*(S0-.5),c*245),z+27),"cut")
for a in(1,-1): bar(f"PADBAR_{'FB'[a<0]}",(a*80-10,-S0,LEVELS[0]),(a*80+10,S0,LEVELS[0]+20),1)
b="C15"; D.box(b,(-125,-125,PAD_Z),(125,125,LEVELS[0]))
for x,y in CO: cone(b,x,y,[(0,PAD_Z-1),(33,PAD_Z-1),(17,PAD_Z+7),(0,PAD_Z+7)],"cut")
for x in(-80,80):
    for y in(-105,105): hole(b,x,y,PAD_Z-1,LEVELS[0]+1,5.5); hole(b,x,y,PAD_Z-1,PAD_Z+5.5,10)
def binn(b,x,y,z):
    r,t,h=BIN; D.box(b,(x-r/2,y-t/2,z),(x+r/2,y+t/2,z+h)); D.box(b,(x-r/2+2.4,y-t/2+2.4,z+2.4),(x+r/2-2.4,y+t/2-2.4,z+h+1),"cut")
for i in range(3):
    for j in range(3): binn(f"BIN_{i}{j}",(i-1)*128,(j-1)*112,LEVELS[1]+26)
P=[b for b in D.seen if b[0]=='C' and b[1:3].isdigit()]
D.color("#3b4048",[b for b in P if b[:3] not in('C12','C13','C03','C16')]); D.color("#e07b1a",[b for b in P if b[:3] in('C12','C13')]); D.color("#2f5f9e",["BATTERY"]+[b for b in D.seen if b[:3]=='BIN']); D.color("#22252a",[b for b in D.seen if b[:3] in('C03','C16') or b.startswith(('MOTOR','SWITCH','LIFT_'))]); D.color("#d9c39a",["PANEL_0","PANEL_1"])
D.color("#b9bec6",[b for b in D.seen if b.startswith(('RAIL','CROSS','AXLE','BRG','COUP','HUB','CASTER','SCREW','LBRG','PULLEY','LEG','SHX','SHY','PADBAR'))]); D.color("#c9a227",[b for b in D.seen if b[:3]=='NUT']); D.color("#c8281e",["ESTOP"]); D.color("#2f6b4f",["LINE_BOARD"])
D.save(H+'/cart.json')
SH=[b for b in D.seen if b.startswith(('LEG','SHX','SHY','PANEL','PADBAR','C15','C16','BIN'))]; UP=["C08","C17"]+[f"C18_{i}" for i in range(4)]+[f"NUT_{i}" for i in range(4)]
json.dump(dict(shelf=SH,lift=UP,robot=[b for b in D.seen if b not in SH]),open(H+'/groups.json','w'))
EX=[("C01_L","C01_drive_pod_left","-Y"),("C01_R","C01_drive_pod_right","+Y"),("C02_L","C02_wheel_x2","-Y"),("C03_L","C03_tyre_TPU_x2","-Y"),("C04_F","C04_tray_x2","-Z"),("C05","C05_line_sensor_holder","+Z"),("C06","C06_lift_deck","-Z"),("C07_F","C07_caster_spacer_x2","-Z"),("C08","C08_lift_plate","+Z"),("C17","C17_guide_tube","+Z"),("C18_0","C18_centring_cone_x4","-Z"),("C09_F","C09_end_plate_front","+X"),("C09_B","C09_end_plate_back","-X"),("C10_FL","C10_bumper_half_x4","-Z"),("C11_C","C11_distance_sensor_holder_x3","-Z"),("C12_FL","C12_shell_front_left","+Z"),("C12_BR","C12_shell_back_right","+Z"),("C13_FR","C13_shell_front_right","+Z"),("C13_BL","C13_shell_back_left","+Z"),("C14","C14_electronics_plate","+Z"),("C15","C15_shelf_lifting_pad","+Z"),("C19","C19_lift_switch_mount","-Z"),("C16_FL","C16_shelf_foot_x4","-Z")]
C=[]
for b,f,_ in EX:
    for k in('step','stl'): C.append({"command":f"file.export_{k}","params":{"path":f"cart/{k}/{f}.{k}","bodies":[b]}})
json.dump({"commands":C},open(H+'/export.json','w')); json.dump({f:o for _,f,o in EX},open(H+'/orient.json','w'))
json.dump({"commands":[{"command":"file.export_step","params":{"path":"cart/step/shelf_robot_with_shelf.step"}},{"command":"file.export_step","params":{"path":"cart/step/shelf_robot.step","bodies":[b for b in D.seen if b not in SH]}}]},open(H+'/export_asm.json','w'))
json.dump({"commands":[{"command":"inspect.interference","params":{}}]},open(H+'/check.json','w'))
