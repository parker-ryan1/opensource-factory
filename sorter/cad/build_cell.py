"""Sorting cell CAD in the arm's own coordinates. python sorter/cad/build_cell.py  then see build.sh"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..']
from sclib import *; from cell_layout import *
D=Doc(); X=BELT_X; ZR=44.; Xa=(1,0,0); Ya=(0,1,0)
def mir(s,a,b): return (X+s*a,X+s*b) if s>0 else (X-b,X-a)
def bx(b,s,x0,x1,y0,y1,z0,z1,k="join"): a,c=mir(s,x0,x1); D.box(b,(a,min(y0,y1),z0),(c,max(y0,y1),z1),k)
def cx(b,s,x0,x1,y,z,d,k="cut"): a,c=mir(s,x0,x1); D.cyl(b,(a,y,z),d,c-a,k,Xa)
# S01 end plates: bearing, belt tension slots, bolt pattern for motor or encoder, link hole
for e,en in((1,'D'),(-1,'I')):
    for s,sn in((1,'far'),(-1,'near')):
        b=f"S01_{en}_{sn}"; bx(b,s,85,95,e*160,e*268,20,67); bx(b,s,85,95,e*205,e*268,8,21)
        cx(b,s,85,92,e*ROLL_Y,ZR,22.1); cx(b,s,84,96,e*ROLL_Y,ZR,14)
        for y in(172,190): bx(b,s,84,96,e*(y-6),e*(y+6),32.25,37.75,"cut")
        for y in(209,261): cx(b,s,88,96,e*y,ZR,4.0)
        cx(b,s,84,96,e*255,14,5.5)
        D.cyl(f"BRG_{en}_{sn}",(mir(s,85,92)[0],e*ROLL_Y,ZR),22,7,"join",Xa); D.cyl(f"BRG_{en}_{sn}",(mir(s,85,92)[0]-1,e*ROLL_Y,ZR),8,9,"cut",Xa)
# rollers with a crown (0.5 mm on radius) that keeps the belt centred
for e,en in((1,'D'),(-1,'I')):
    b=f"S02_{en}"; y=e*ROLL_Y; pts=[(-58,4.05),(-58,15),(-20,15.5),(20,15.5),(58,15),(58,4.05)]
    D.cmd("sketch.create",plane={"origin":[X,y,ZR],"x_dir":[1,0,0],"y_dir":[0,0,1]},name=f"sk_{b}"); D.cmd("sketch.line",points=[list(p) for p in pts],closed=True); D.cmd("sketch.finish")
    D.cmd("solid.revolve",sketch=f"sk_{b}",axis={"origin":[X,y,ZR],"dir":[1,0,0]},angle="360 deg",**D._op(b,"join"))
    for x in(-50,50): D.cyl(b,(X+x,y,ZR),3.3,20,"cut")
    D.cyl(f"SHAFT_{en}",(X-91,y,ZR),8,91+(112 if e>0 else 105),"join",Xa)
# frame rails, 2020 extrusion simplified to a plain bar with bolt slots
for s,sn in((1,'far'),(-1,'near')):
    b=f"RAIL_{sn}"; bx(b,s,65,85,-200,200,25,45)
    for x0,x1,z0,z1 in((79,86,32,38),(64,71,32,38),(72,78,39,46),(72,78,24,31)): bx(b,s,x0,x1,-201,201,z0,z1,"cut")
# S03 slider bed, two equal halves
for e,en in((1,'D'),(-1,'I')):
    b=f"S03_{en}"; D.box(b,(X-62,min(0,e*212),54.3),(X+62,max(0,e*212),59.3))
    for s in(1,-1):
        bx(b,s,58,85,0,e*212,45,59.3)
        for y in(40,160): D.cyl(b,(X+s*75,e*y,44),5.5,17,"cut"); D.cyl(b,(X+s*75,e*y,53),10,8,"cut")
    for y in(8,100,192): D.box(b,(X-59,min(e*(y-2),e*(y+2)),47),(X+59,max(e*(y-2),e*(y+2)),55))
# S04 feet
for e,en in((1,'D'),(-1,'I')):
    b=f"S04_{en}"; D.box(b,(X-107,e*120-15,0),(X+107,e*120+15,15))
    for s in(1,-1): bx(b,s,63,85,e*120-15,e*120+15,14,25); D.cyl(b,(X+s*75,e*120,-1),5.5,27,"cut"); D.cyl(b,(X+s*75,e*120,-1),10.5,8,"cut"); D.cyl(b,(X+s*97,e*120,-1),5.5,17,"cut")
# S05 motor box, S06 encoder box: same two bolts on the end plate
def pod(b,y,depth,bore):
    D.box(b,(X+95,y-32,ZR-10),(X+99,y+32,ZR+10)); D.box(b,(X+95,y-22,ZR-22),(X+95+depth,y+22,ZR+22)); D.cyl(b,(X+94,y,ZR),34,depth-3,"cut",Xa); D.cyl(b,(X+94,y,ZR),bore,depth+2,"cut",Xa)
    for d in(-26,26): D.cyl(b,(X+94,y+d,ZR),3.4,6,"cut",Xa)
pod("S05",ROLL_Y,42,22.6); D.box("S05",(X+103,ROLL_Y-9,ZR+10),(X+129,ROLL_Y+9,ZR+23),"cut")
for a in(-15.5,15.5):
    for c in(-15.5,15.5): D.cyl("S05",(X+128,ROLL_Y+a,ZR+c),3.4,10,"cut",Xa)
D.box("MOTOR",(X+137,ROLL_Y-21,ZR-21),(X+177,ROLL_Y+21,ZR+21)); D.cyl("MOTOR",(X+135.2,ROLL_Y,ZR),22,2,"join",Xa); D.cyl("MOTOR",(X+113,ROLL_Y,ZR),5,25,"join",Xa)
pod("S06",-ROLL_Y,14,12.5)
for a in(-8,8):
    for c in(-8,8): D.cyl("S06",(X+103,-ROLL_Y+a,ZR+c),2.1,8,"cut",Xa)
# S07 link plate to the next module
D.box("S07",(X-101,238,7),(X-95.5,301,21)); [D.cyl("S07",(X-102,y,14),5.5,8,"cut",Xa) for y in(255,285)]
# camera mast, S08 clamps, S09 camera arm
D.box("MAST",(X+85,CAM_Y-10,25),(X+105,CAM_Y+10,375))
for s,sn in((1,'a'),(-1,'b')):
    b=f"S08_{sn}"; y=CAM_Y+s*10; q=lambda a,c:(min(y+s*a,y+s*c),max(y+s*a,y+s*c))
    D.box(b,(X+85,q(0,38)[0],25),(X+92,q(0,38)[1],45)); D.box(b,(X+85,q(0,7)[0],25),(X+105,q(0,7)[1],105)); D.cyl(b,(X+84,y+s*26,35),5.5,10,"cut",Xa)
    for z in(60,90): D.cyl(b,(X+95,q(-1,8)[0],z),5.5,9,"cut",Ya)
D.box("S09",(X+78,CAM_Y-15,318),(X+85,CAM_Y+15,367)); D.box("S09",(X+24,CAM_Y-12,355),(X+80,CAM_Y+12,367)); D.box("S09",(X-25,CAM_Y-25,CAM_Z),(X+25,CAM_Y+25,CAM_Z+5)); D.vpoly("S09",[(30,356),(79,356),(79,320)],(X,CAM_Y,0),(1,0),6)
D.cyl("S09",(X,CAM_Y,CAM_Z-1),20,8,"cut"); [D.cyl("S09",(X+a,CAM_Y+c,CAM_Z-1),2.2,8,"cut") for a in(-14,14) for c in(-14,14)]; [D.cyl("S09",(X+77,CAM_Y+a,z),5.5,9,"cut",Xa) for a,z in((0,326),(0,362))]
# belt (for clash checks) : two strands
D.box("BELT_TOP",(X-55,-ROLL_Y,59.5),(X+55,ROLL_Y,61)); D.box("BELT_LOW",(X-55,-ROLL_Y,27),(X+55,ROLL_Y,28.5))
# S10 bins
def binn(b,x,y,az):
    r,t,h=BIN; D.poly(b,rect(-r/2,r/2,-t/2,t/2),0,h,"join",(x,y),az); w=2.4; D.poly(b,rect(-r/2+w,r/2-w,-t/2+w,t/2-w),w,h,"cut",(x,y),az)
for k in range(3): binn(f"S10_{k+1}",*bin_xy(k),BIN_AZ[k])
binn("S10_4",*END_BIN,0)
# S11-13 test parts, laid out clear of the cell
P=(X+260,0)
D.poly("S11",gear_outline(),0,PART_H,"join",P); D.cyl("S11",(P[0],P[1],-1),8,22,"cut"); D.poly("S12",BRACKET,0,PART_H,"join",(P[0],70)); D.cyl("S13",(P[0],140,0),36,PART_H); D.cyl("S13",(P[0],140,-1),18,22,"cut")
D.color("#3b4048",[b for b in D.seen if b[:3] in('S01','S04','S05','S06','S07','S08')]); D.color("#d9601f",[b for b in D.seen if b[:3] in('S02','S09','S10','S11','S12','S13')]); D.color("#b9bec6",[b for b in D.seen if b.startswith(('RAIL','MAST','SHAFT','BRG'))]); D.color("#e8e8e4",['S03_D','S03_I']); D.color("#2f6b4f",['BELT_TOP','BELT_LOW'])
D.save(H+'/cell.json')
