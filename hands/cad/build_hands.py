"""Robot hands. +Z points from the robot flange to the work. One finger is drawn; the opposite one is the same part turned 180 deg about Z."""
import sys; sys.path.insert(0,'drone_tools')
from sclib import *
D=Doc(); XC=float(sys.argv[1]) if len(sys.argv)>1 else 22.0      # carriage position, 10 (closed) .. 35 (open)
SP=230; ox=0
def bx(b,lo,hi,k="join",sg=1):
    a=[sg*lo[0],sg*hi[0]]; c=[sg*lo[1],sg*hi[1]]; D.box(b,(ox+min(a),min(c),lo[2]),(ox+max(a),max(c),hi[2]),k)
def cy(b,p,d,h,k="join",axis=(0,0,1),sg=1): D.cyl(b,(ox+sg*p[0],sg*p[1],p[2]),d,h,k,(axis[0]*sg,axis[1]*sg,axis[2]))
R=lambda r,a:(r*cos(radians(a)),r*sin(radians(a)))
def toolplate(b):
    cy(b,(0,0,0),64,5); cy(b,(0,0,5),54,5)
    for a in(45,135,225,315): cy(b,(*R(24,a),-1),10.2,4.1,"cut"); cy(b,(*R(19,a),-1),3.4,12,"cut"); cy(b,(*R(19,a),-1),6.4,4.2,"cut")
    cy(b,(*R(24,0),-1),6.1,8,"cut"); D.box(b,(ox-24.9,-3.05,-1),(ox-22.0,3.05,7),"cut"); cy(b,(-24,0,-1),6.1,8,"cut")   # round hole + slot for the two dowels
    D.box(b,(ox-9,20.5,-1),(ox+9,25.5,11),"cut"); cy(b,(0,-23,-1),5,12,"cut")               # contact block, air port
def neck(b,z=10,h=5):   # body flange with inserts that take the tool-plate screws
    cy(b,(0,0,z),54,h)
    for a in(45,135,225,315): cy(b,(*R(19,a),z-1),4.0,h+.0,"cut")
# H00 master half (stays on the robot)
cy("H00",(0,0,-20),64,20)
for a in(45,135,225,315): cy("H00",(*R(15,a),-21),4.5,22,"cut"); cy("H00",(*R(15,a),-14),8.2,15,"cut"); cy("H00",(*R(24,a),-5.1),10.2,6,"cut")
for x in(24,-24): cy("H00",(x,0,-10),6.0,11,"cut")
D.box("H00",(ox-9,20.5,-21),(ox+9,25.5,1),"cut"); cy("H00",(0,-23,-21),5,22,"cut")
for i,x in enumerate((24,-24)): cy(f"DOWEL{i+1}",(x,0,-10),5.96,15)
# jaw module
toolplate("H01"); bx("H02",(-52,-34,10),(52,34,13)); cy("H02",(0,0,13),54,3); bx("H02",(-52,-34,10),(52,-31,42.2)); bx("H02",(-52,31,10),(52,34,42.2)); bx("H02",(-52,-34,10),(-49,34,42.2)); bx("H02",(49,-34,10),(52,34,42.2))
for a in(45,135,225,315): cy("H02",(*R(19,a),9),4.0,6.9,"cut")
bx("H02",(49-1,-6,18),(53,6,26),"cut")
for x in(-46,46):
    for y in(-28,28): cy("H02",(x,y,13),9,29.2); cy("H02",(x,y,34),4.0,9,"cut")
bx("H03",(-52,-34,42.2),(52,34,48)); bx("H03",(-10.4,-10.4,41),(30.4,10.4,49),"cut")
for x in(-46,46):
    for y in(-28,28): cy("H03",(x,y,41),3.4,8,"cut")
for x in(-14.75,34.75):
    for y in(-5,5): cy("H03",(x,y,41),4.0,8,"cut")
for y in(-22,22):
    for x in(-40,-20,0,20,40): cy("H03",(x,y,41),2.9,8,"cut")
bx("SERVO",(-10,-10,16.2),(30,10,52.4)); bx("SERVO",(-17.25,-10,39.7),(37.25,10,42.2)); cy("SERVO",(0,0,52.4),6,3); cy("HORN",(0,0,55.4),22,4.6)
for s,n in((1,"A"),(-1,"B")):
    bx("RAIL"+n,(-50,17.5,48),(50,26.5,54.5),sg=s); bx("BLOCK"+n,(XC-14.45,12,50.2),(XC+14.45,32,58),sg=s); bx("BLOCK"+n,(XC-15,17,47),(XC+15,27,55),"cut",sg=s)
# pinion 20T m1 (trapezoid teeth) and racks
def gear(b,z,z0,h):
    p=[]; 
    for i in range(z):
        a=360/z*i
        for r,da in((z/2-1.25,-6.6),(z/2,-4.4),(z/2+1,-2.4),(z/2+1,2.4),(z/2,4.4),(z/2-1.25,6.6)): p.append(R(r,a+da+90))   # a tooth points at +Y
    D.poly(b,[(x,y) for x,y in p],z0,h,o=(ox,0))
def pinion():
    gear("H04",20,60.2,7)
    for a in(0,90,180,270): cy("H04",(*R(6,a),59),2.6,9,"cut")
def carriage(n,s):
    b="H05"+n; bx(b,(XC-15,14,58),(XC+15,33,67.9),sg=s); bx(b,(XC-45,11.4,60.4),(XC+15,16,67),sg=s)
    ph=XC  # rack phase: pinion turns XC/10 rad; shown at the drawn position, so the teeth are placed to mesh there
    k0=ceil((XC-44)/pi); 
    for k in range(-14,14):
        x=(k+.5)*pi
        if x-1.6<XC-45 or x+1.6>XC+5: continue
        pts=[(x-1.18,11.5),(x-.74,10),(x-.4,9.1),(x+.4,9.1),(x+.74,10),(x+1.18,11.5)]; D.poly(b,[(s*u,s*v) for u,v in pts],60.4,6.6,o=(ox,0))
    for dx in(-7.5,7.5):
        for y in(17,27): cy(b,(XC+dx,y,57),3.4,12,"cut",sg=s); cy(b,(XC+dx,y,61.5),6.4,7,"cut",sg=s)
    for dx in(-11.5,11.5):
        for y in(18,30): cy(b,(XC+dx,y,60),4.0,9,"cut",sg=s)
def fbase(b,s,x1=0.):   # finger foot on the carriage, reaching over the pinion to the centre line
    bx(b,(XC-10+min(0,x1),-9,68),(XC+15,33,74),sg=s)
    for dx in(-11.5,11.5):
        for y in(18,30): cy(b,(XC+dx,y,67),3.4,8,"cut",sg=s); cy(b,(XC+dx,y,71),6.4,4,"cut",sg=s)
def stem(b,s,x0,x1,z1,w=9): bx(b,(XC+x0,-w,73),(XC+x1,w,z1),sg=s); 
def fing(kind,b,s):
    if kind=="F1":   # motor bell 33.5 mm: hollow jaw
        bx(b,(XC-15,-12,68),(XC+15,33,74),sg=s) if 0 else fbase(b,s); stem(b,s,-6,4,110,12); bx(b,(XC-9,-12,92),(XC+4,12,110),sg=s); cy(b,(XC-10-12.2,0,91),34.5,20,"cut",sg=s)
    if kind=="F2":   # 16 mm tube: V jaw along Y
        fbase(b,s); stem(b,s,-10,2,110,15); 
        n="v"; D.vpoly(b,[(-9.5,-9.5),(0,0),(-9.5,9.5)],(ox+s*(XC-3.5),0,101),(s,0),40,"cut")
    if kind=="F3":   # battery 66 mm wide: pads set outboard, 1.5 mm rubber facing glued on
        bx(b,(XC-10,-9,68),(XC+30,33,74),sg=s); [ (cy(b,(XC+dx,y,67),3.4,8,"cut",sg=s),cy(b,(XC+dx,y,71),6.4,4,"cut",sg=s)) for dx in(-11.5+0,11.5) for y in(18,30) if dx>-10]
        bx(b,(XC-15,14,68),(XC-9,33,74),sg=s); cy(b,(XC-11.5,18,67),3.4,8,"cut",sg=s); cy(b,(XC-11.5,30,67),3.4,8,"cut",sg=s); cy(b,(XC-11.5,18,71),6.4,4,"cut",sg=s); cy(b,(XC-11.5,30,71),6.4,4,"cut",sg=s)
        bx(b,(XC+14,-28,73),(XC+20,28,125),sg=s); D.vpoly(b,[(20,73.5),(30,73.5),(20,100)],(ox,0,0),(s,0),8) if 0 else bx(b,(XC+19,-4,73),(XC+30,4,95),sg=s)
    if kind=="F4":   # soft fin finger (TPU 95A): two walls that meet at the tip, with cross ribs, bends around printed shells
        fbase(b,s); p=[(XC-10,74),(XC+12,74),(XC-7.5,140),(XC-10,140)]; D.vpoly(b,p,(ox,0,-.5),(s,0),18)
        for z0,z1 in((78,88),(91,101),(104,113),(116,123)):
            e=lambda z:XC+12-(z-74)*19.5/66-2.6
            D.vpoly(b,[(XC-7.5,z0),(e(z0),z0),(e(z1),z1),(XC-7.5,z1)],(ox,0,0),(s,0),20,"cut")
    if kind=="F5":   # small electronics: slim ESD tips
        fbase(b,s); stem(b,s,-10,-2,95,6); bx(b,(XC-10,-3,94),(XC-6,3,122),sg=s)
    if kind=="F6":   # connector squeeze: forked hooks push both halves together along the jaw axis, so the arm carries no force
        fbase(b,s); stem(b,s,-10,0,100,9); bx(b,(XC-10,-9,98),(XC-4,9,122),sg=s); bx(b,(XC-11,-4,108),(XC-3,4,123),"cut",sg=s)
FN={"F1":"motor","F2":"tube","F3":"battery","F4":"soft","F5":"electronics","F6":"connector"}
pinion(); carriage("A",1); carriage("B",-1)
for i,k in enumerate(FN):
    if i: ox=i*SP
    for s,n in((1,"A"),(-1,"B")): fing(k,f"H1{i+1}{n}",s)
# H20 vacuum hand
ox=6*SP; toolplate("H01_V"); neck("H20",10,6); bx("H20",(-45,-9,13),(45,9,23))
for x in(-35,35): cy("H20",(x,0,12),10.2,12,"cut"); cy(f"CUP{'LR'[x>0]}",(x,0,12),10,30); cy(f"CUP{'LR'[x>0]}",(x,0,42),20,10)
cy("H20",(0,-23,9),5,8,"cut")
for a in(45,135,225,315): cy("H20",(*R(19,a),9),4.0,6,"cut")
# H30 screwdriver hand: 37 mm gearmotor, sprung bit
ox=7*SP; toolplate("H01_S"); neck("H30",10,3); cy("H30",(0,0,13),46,80); cy("H30",(0,0,13.0+3),38,74,"cut"); bx("H30",(-30,-5,18),(0,5,32),"cut")
for a in(45,135,225,315): cy("H30",(*R(19,a),9),4.0,4.5,"cut")
cy("H30",(0,0,89),13,5,"cut")
for i in range(6): cy("H30",(*R(15.5,60*i),89),3.4,5,"cut")
cy("GEARMOTOR",(0,0,18),37,72); cy("GEARMOTOR",(0,0,90),12,5); cy("GEARMOTOR",(0,0,95),6,15); cy("BIT",(0,0,97),12,38); cy("BIT",(0,0,96),6,14.1,"cut"); cy("BIT",(0,0,135),4,25)
# H40 camera / barcode hand
ox=8*SP; toolplate("H01_C"); neck("H40",10,3); bx("H40",(-22,-22,13),(22,22,43)); bx("H40",(-19,-19,16),(19,19,44),"cut"); bx("H40",(-23,-5,20),(-18,5,30),"cut")
for a in(45,135,225,315): cy("H40",(*R(19,a),9),4.0,4.5,"cut")
bx("H41",(-22,-22,43),(22,22,46)); cy("H41",(0,0,42),16,5,"cut"); cy("LIGHT",(0,0,46),40,5); cy("LIGHT",(0,0,45),20,7,"cut")
# H50 docking fork (one per hand)
ox=9*SP; bx("H50",(-45,-40,5.5),(45,40,9.5)); bx("H50",(-27.75,-41,5),(27.75,0,10),"cut"); cy("H50",(0,0,5),55.5,5,"cut"); bx("H50",(-45,36,-40),(45,40,9.5))
for x in(-35,35): cy("H50",(x,35,-25),5.5,6,"cut",(0,1,0))
D.color("#e2632b",[b for b in D.seen if b.startswith("H1")]); D.color("#33383f",[b for b in D.seen if b[0]=="H" and not b.startswith("H1") and b!="HORN"]); D.color("#9aa1ab",[b for b in D.seen if b[0]!="H" or b=="HORN"])
D.save("hands/cad/hands.json")
