"""Bin lift station CAD. python binlift/cad/build.py, then see build.sh. L01.. are printed; the rest is bought."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../common/cad',H+'/..']
from sclib import *; from layout import *
D=Doc(); Xa=(1,0,0); Ya=(0,1,0); t=LEVELS[1]-STEP; ZC=t-45
def hz(b,x,y,z0,z1,d,k="cut"): D.cyl(b,(x,y,z0),d,z1-z0,k)
def hx(b,x0,x1,y,z,d,k="cut"): D.cyl(b,(x0,y,z),d,x1-x0,k,Xa)
def hy(b,x,y0,y1,z,d,k="cut"): D.cyl(b,(x,min(y0,y1),z),d,abs(y1-y0),k,Ya)
def yb(b,s,x0,x1,y0,y1,z0,z1,k="join"): D.box(b,(x0,min(s*y0,s*y1),z0),(x1,max(s*y0,s*y1),z1),k)
SX,SY=446.,268.
for s,n in((1,'L'),(-1,'R')):
    yb(f"POST_{n}",s,380,420,290,310,20,980); yb(f"BASE_{n}",s,250 if 0 else 350,780,290,310,0,20); yb(f"ZRAIL_{n}",s,394,406,282,290,120,900); yb(f"ZBLOCK_{n}",s,386.5,413.5,277,287,ZC-22.7,ZC+22.7); yb(f"ZBLOCK_{n}",s,393.8,406.2,281.8,288,ZC-24,ZC+24,"cut")
    # L01 side plate: carries the beam end, a lift nut and a rail block
    b=f"L01_{n}"; yb(b,s,366,434,265,277,ZC-38,ZC+38); yb(b,s,430,462,257,277,ZC-12,ZC+12); hz(b,SX,s*SY,ZC-13,ZC+13,10.4)
    for k in range(4): hz(b,SX+8*cos(radians(90*k+45)),s*SY+8*sin(radians(90*k+45)),ZC-13,ZC+13,3.0)
    for x in(390,410):
        for z in(-10,10): hy(b,x,s*264,s*278,ZC+z,3.4); hy(b,x,s*264,s*268.5,ZC+z,6.4)
    for x in(390,410): hy(b,x,s*264,s*278,ZC-27 if 0 else ZC,5.4)
    hz(f"NUT_{n}",SX,s*SY,ZC-15.5,ZC-12,22,"new"); hz(f"NUT_{n}",SX,s*SY,ZC-12,ZC-1.5,10.2,"join"); hz(f"NUT_{n}",SX,s*SY,ZC-17,ZC,8)
    hz(f"SCREW_{n}",SX,s*SY,62,962,8,"new")
    # L02 bottom and L03 top bearing brackets on the posts' back faces
    for b,z0,z1,p0 in((f"L02_{n}",56,72,62),(f"L03_{n}",932,948,936)):
        yb(b,s,420,464,250,310,z0,z1); yb(b,s,420,428,250,310,z0-14,z1+14); hz(b,SX,s*SY,p0,p0+30,22.1) if z0<100 else hz(b,SX,s*SY,p0,z1+1,22.1); hz(b,SX,s*SY,z0-1,z1+1,14 if z0>100 else 6)
        for z in(z0-7,z1+7): hx(b,419,429,s*300,z,5.5)
        g="BRG_"+b; hz(g,SX,s*SY,p0,p0+7,22,"new"); hz(g,SX,s*SY,p0-1,p0+8,8)
    hz(f"ZPULLEY_{n}",SX,s*SY,945,961,16,"new"); hz(f"ZPULLEY_{n}",SX,s*SY,944,962,8)
# the lift motor stands on the left bracket's neighbour, with its own pulley in the belt loop
D.box("L04",(420,178,926),(478,246,934)); D.box("L04",(420,178,900),(428,246,934)); hz("L04",456,212,925,935,23)
for a in(-15.5,15.5):
    for c in(-15.5,15.5): D.box("L04",(456+a-1.7,212+c-4,925),(456+a+1.7,212+c+4,935),"cut")
[hx("L04",419,429,y,z,5.5) for y,z in((190,912),(234,912))]
D.box("ZMOTOR",(435,191,886),(477,233,926)); hz("ZMOTOR",456,212,926,960,5,"join"); hz("ZPULLEY_M",456,212,945,961,16,"new"); hz("ZPULLEY_M",456,212,944,962,5)
D.box("TOPBAR",(380,-290,960),(420,290,980)); D.box("MIDBAR",(420,-290,880) if 0 else (380,-290,0),(420,290,20)); D.box("MOTORBAR",(400,-290,900) if 0 else (400,-282,905),(420,282,925))
# beam across, with a rail for the carriage
D.box("BEAM",(380,-265,ZC-10),(420,265,ZC+10)); D.box("YRAIL",(394,-245,ZC+10),(406,245,ZC+18))
for y,n in((-32,'a'),(32,'b')): D.box(f"YBLOCK_{n}",(386.5,y-22.7,ZC+13),(413.5,y+22.7,ZC+23)); D.box(f"YBLOCK_{n}",(393.8,y-24,ZC+12),(406.2,y+24,ZC+18.2),"cut")
# L05 carriage and tray in one piece
b="L05"; D.box(b,(246,-62,t-22),(500,62,t-14)); D.box(b,(246,-62,t-14),(372.5,62,t)); 
for s in(1,-1):
    D.poly(b,[(246,s*61.5),(268,s*53.5),(372.5,s*53.5),(372.5,s*62),(246,s*62)][::s],t-1,16)
for y in(-32,32):
    for a in(-10,10):
        for c in(-10,10): hz(b,400+a,y+c,t-23,t-13,3.4); hz(b,400+a,y+c,t-17.5,t-13,6.4)
D.box(b,(389,-15,t-15),(447,15,t+12)); [hz(b,418+a,c,t-5,t+13,2.8) for a in(-10,10) for c in(-10,10)]        # stand for the reach block
for x in(440,494):
    for y in(-21,50): D.cyl(b,(x,y,t-15),12,50); hz(b,x,y,t+12,t+36,2.8)                      # posts for the reach motor bracket
[hz(b,x,y,t-23,t-12,2.8) for x in(342,369) for y in(-8,8)]
b="L13"; D.box(b,(336,-12,t-26),(375,12,t-22)); D.box(b,(350,-12,t-40),(361,12,t-22)); D.box(b,(354.6,-13,t-41),(357,13,t-29),"cut"); [hz(b,x,y,t-27,t-21,3.4) for x in(342,369) for y in(-8,8)]   # belt grip, screwed under the tray
b="L05"
# reach: the rail itself slides, so nothing sticks out while the carriage moves up or down
D.box("XBLOCK",(395.3,-13.5,t+12),(440.7,13.5,t+22)); D.box("XBLOCK",(394,-6.2,t+16.8),(442,6.2,t+23),"cut"); D.box("XRAIL",(382,-6,t+17),(702,6,t+25))
def rack(b,x0,x1,y,z0,h):
    n=int((x1-x0)/pi); p=[(x0,y-12)]
    for i in range(n): u=x0+i*pi; p+=[(u,y-1.25),(u+.45,y-1.25),(u+1.17,y+.95),(u+1.97,y+.95),(u+2.69,y-1.25)]
    D.poly(b,p+[(x1,y-1.25),(x1,y-12)],z0,h)
rack("L06a",382,382+47*pi,8,t+25,9); rack("L06b",382+43*pi,652,8,t+25,9) if 0 else rack("L06b",382+47*pi,702,8,t+25,9)
for b,xs in(("L06a",(392,442,492)),("L06b",(542,592,642,692))): [(hz(b,x,-0,t+24,t+35,3.4),hz(b,x,0,t+30,t+35,6.4)) for x in xs]
def gear(b,x,y,z,h,n,a0=0):
    r=n/2; q=[]
    for i in range(n):
        for f,rr in((-.36,r-1.25),(-.14,r+.95),(.14,r+.95),(.36,r-1.25)): a=2*pi*(i+f)/n+a0; q.append((x+rr*cos(a),y+rr*sin(a)))
    D.poly(b,q,z,h)
PY=8+10+.15; gear("L07",467,PY,t+24.5,9,20,-.0176); hz("L07",467,PY,t+24,t+34,5.1)
b="L08"; D.box(b,(434,-27,t+35),(500,56,t+40)); hz(b,467,PY,t+34,t+41,23); D.box(b,(430,-15,t+32),(502,13.5,t+34.8),"cut") if 0 else None
for a in(-15.5,15.5):
    for c in(-15.5,15.5): D.box(b,(467+a-1.7,PY+c-3,t+34),(467+a+1.7,PY+c+3,t+41),"cut")
for x in(440,494):
    for y in(-21,50): hz(b,x,y,t+34,t+41,3.4)
D.box("XMOTOR",(446,PY-21,t+40),(488,PY+21,t+74)); hz("XMOTOR",467,PY,t+18,t+40,5,"join")
# L09 touch head and L10 hook: the hook drops over the bin's wall, so it can pull and push
b="L09"; D.box(b,(FACE+3,-26,t+8),(382,26,t+46)); D.box(b,(382,-9,t+34.2),(404,9,t+38)); D.box(b,(377,-26,t+34.2),(404,-15,t+46)); D.box(b,(377,15,t+38),(404,26,t+46))
for y in(-16,16): hx(b,376,383,y,t+16,3.4)
hx(b,376,383,0,t+16,7); hz(b,392,0,t+33,t+39,3.4)
D.box("PROBE",(FACE,-13,t+11),(FACE+3,13,t+21)); hy("SHAFT_H",391,-26,26,t+42,4,"new"); hy(b,391,-27,27,t+42,4.2)
b="L10"; D.box(b,(386,-14.5,t+38.6),(396,14.5,t+55)); D.box(b,(364,-14.5,t+51.5),(396,14.5,t+55)); D.box(b,(364,-14.5,t+40),(367.5,14.5,t+55)); hy(b,391,-15,15,t+42,4.0)
# Y belt motor and idler under the beam's front edge
for s,n in((-1,'L11'),(1,'L12')):
    yb(n,s,334,380,216,264,ZC-10,ZC-4); yb(n,s,374,380,216,264,ZC-10,ZC+10); [hx(n,373,381,s*y,ZC+3,5.5) for y in(226,254)]
    if s<0:
        hz(n,355,s*240,ZC-11,ZC-3,23); [D.box(n,(355+a-1.7,s*240+c-3,ZC-11),(355+a+1.7,s*240+c+3,ZC-3),"cut") for a in(-15.5,15.5) for c in(-15.5,15.5)]
    else: hz(n,355,s*240,ZC-11,ZC-3,5.2)
D.box("YMOTOR",(334,-261,ZC-50),(376,-219,ZC-10)); hz("YMOTOR",355,-240,ZC-10,ZC+13,5,"join"); hz("YPULLEY",355,-240,ZC-3,ZC+12,16,"new"); hz("YPULLEY",355,-240,ZC-4,ZC+13,5); hz("YIDLER",355,240,ZC-3,ZC+12,16,"new"); hz("YIDLER",355,240,ZC-4,ZC+13,5)
# surroundings for the picture and the clash check
CTX=[]
def ctx(b,lo,hi): D.box(b,lo,hi); CTX.append(b)
ctx("BENCH",(-330,-420,BENCH-25),(EDGE,420,BENCH))
for a in(1,-1):
    for c in(1,-1): ctx(f"SHELFLEG{a}{c}",(min(a*220,a*240)+PARK,min(c*220,c*240),0),(max(a*220,a*240)+PARK,max(c*220,c*240),400))
for i,z in enumerate(LEVELS):
    ctx(f"BOARD{i}",(-256,-240,z-26),(EDGE,240,z)); 
    for y in COLS:
        for x in(ROW2,BIN_X):
            if i==1 and y==0 and x>0: x=TRAY_X; zz=t
            else: zz=z
            n=f"BIN{i}_{int(y)}_{int(x)}"; ctx(n,(x-60,y-52,zz),(x+60,y+52,zz+50)); D.box(n,(x-60+WALL,y-52+WALL,zz+WALL),(x+60-WALL,y+52-WALL,zz+51),"cut")
P=[b for b in D.seen if b[0]=='L' and b[1:3].isdigit()]
D.color("#e07b1a",[b for b in P if b[:3] in('L05','L09','L10')]); D.color("#3b4048",[b for b in P if b[:3] not in('L05','L09','L10')]); D.color("#22252a",[b for b in D.seen if 'MOTOR' in b and b!='MOTORBAR'])
D.color("#b9bec6",[b for b in D.seen if b.startswith(('POST','BASE','ZRAIL','ZBLOCK','SCREW','BRG','ZPULLEY','TOPBAR','MIDBAR','MOTORBAR','BEAM','YRAIL','YBLOCK','XBLOCK','XRAIL','YPULLEY','YIDLER','SHAFT','SHELFLEG'))]); D.color("#c9a227",['NUT_L','NUT_R']); D.color("#2f5f9e",[b for b in CTX if b[:3]=='BIN']); D.color("#d9c39a",['BENCH','BOARD0','BOARD1']); D.color("#c8281e",['PROBE'])
D.save(H+'/model.json')
EX=[("L01_L","L01_side_plate_left","+Y"),("L01_R","L01_side_plate_right","-Y"),("L02_L","L02_bottom_bearing_left","-X"),("L02_R","L02_bottom_bearing_right","-X"),("L03_L","L03_top_bearing_left","-X"),("L03_R","L03_top_bearing_right","-X"),("L04","L04_lift_motor_plate","+Z"),("L05","L05_carriage_tray","-Z"),("L06a","L06_rack_front","-Z"),("L06b","L06_rack_back","-Z"),("L07","L07_pinion","-Z"),("L08","L08_reach_motor_plate","-Z"),("L09","L09_touch_head","-X"),("L10","L10_hook","+Y"),("L11","L11_belt_motor_bracket","-Z"),("L12","L12_belt_idler_bracket","-Z"),("L13","L13_belt_grip","+Z")]
C=[]
for b,f,_ in EX:
    for k in('step','stl'): C.append({"command":f"file.export_{k}","params":{"path":f"binlift/{k}/{f}.{k}","bodies":[b]}})
C.append({"command":"file.export_step","params":{"path":"binlift/step/bin_lift_assembly.step","bodies":[b for b in D.seen if b not in CTX]}})
json.dump({"commands":C},open(H+'/export.json','w')); json.dump({f:o for _,f,o in EX},open(H+'/orient.json','w')); XG=['XRAIL','L06a','L06b','L09','L10','PROBE','SHAFT_H']; YG=XG+['L05','L07','L08','L13','XBLOCK','XMOTOR','YBLOCK_a','YBLOCK_b','BIN1_0_312']; ZG=YG+['BEAM','YRAIL','L11','L12','YMOTOR','YPULLEY','YIDLER']+[a+b for a in('L01_','NUT_','ZBLOCK_') for b in 'LR']
SB=[b for b in CTX if b[:3]=='BIN']; lo,hi=LIMITS['Z'][0]-t,LIMITS['Z'][1]-t; X=[XG,(-68*pi,0,0)]      # a whole number of teeth, because the gear is drawn standing still
PO={'reach into top shelf':{'move':[X],'skip':SB},'reach into low shelf':{'move':[X,[ZG,(0,0,LEVELS[0]-STEP-t)]],'skip':SB},'reach over bench':{'move':[X,[ZG,(0,0,BENCH-STEP-t)]],'skip':SB}}
for a,y in(('left',130),('right',-130)):
    for c,z in(('bottom',lo),('top',hi)): PO[f'{c} {a}']={'move':[[YG,(0,y,0)],[ZG,(0,0,z)]],'skip':[b for b in SB if b!='BIN1_0_312']}
json.dump({"bodies":[b for b in D.seen if b not in CTX],"context":CTX,"poses":PO},open(H+'/bodies.json','w'))
