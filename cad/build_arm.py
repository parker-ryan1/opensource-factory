"""Generates cad/arm.json (a SolidCraft command script) for the 5-DOF arm.
Build: solidcraft-cli run cad/arm.json --save cad/arm_master.sc
Link lengths L1,L2,L3 are SolidCraft parameters; everything outboard follows them."""
import json,os
from math import *
C=[]; PARTS={}
def cmd(c,**p): C.append({"command":c,"params":p}); return p
def add(o,v):
    if isinstance(o,str): return f"{o}+({v:.5f})"
    return round(o+v,5)
ZS=194.0; E="L1"; W="L1+L2"; G="L1+L2+104.2"
dM3,dM4,dM5="dM3","dM4","dM5"
AX={'X':0,'Y':1,'Z':2}
class F:
    """axis-aligned local frame: origin, and world axis of local u,v,n e.g. '+X'"""
    def __init__(s,o,u='+X',v='+Y',n='+Z'):
        s.o=o; s.a=[(AX[k[1]],1 if k[0]=='+' else -1) for k in (u,v,n)]
    def w(s,p):
        r=[0,0,0]
        for (i,sg),c in zip(s.a,p): r[i]=sg*c
        return r
    def pt(s,p): return [add(o,c) for o,c in zip(s.o,s.w(p))]
    def dir(s,p): return s.w(p)
n_=[0]
def op(body,kind,first):
    n_[0]+=1
    if first: return dict(operation="new",body_name=body,name=f"{body}_{n_[0]}")
    return dict(operation=kind,targets=[body],name=f"{body}_{n_[0]}")
seen=set()
def box(b,f,lo,hi,k="join"):
    a,c=f.w(lo),f.w(hi); m=[min(x,y) for x,y in zip(a,c)]; M=[max(x,y) for x,y in zip(a,c)]
    d=[round(y-x,5) for x,y in zip(m,M)]
    cmd("solid.box",length=d[0],width=d[1],height=d[2],corner=[add(o,x) for o,x in zip(f.o,m)],**op(b,k,b not in seen)); seen.add(b)
def cyl(b,f,base,d,h,k="join",axis=(0,0,1)):
    cmd("solid.cylinder",diameter=d,height=round(h,5),base=f.pt(base),axis=f.dir(axis),**op(b,k,b not in seen)); seen.add(b)
def poly(b,plane,pts,dist,k="join"):
    nm=f"sk_{b}_{n_[0]}"
    cmd("sketch.create",plane=plane,name=nm); cmd("sketch.line",points=[[round(x,4),round(y,4)] for x,y in pts],closed=True); cmd("sketch.finish")
    cmd("solid.extrude",sketch=nm,distance=dist,**op(b,k,b not in seen)); seen.add(b)
def part(pn,bodies,desc,mat,rho,fill,orient,group,qty=None):
    PARTS[pn]=dict(bodies=bodies,desc=desc,mat=mat,rho=rho,fill=fill,orient=orient,group=group,qty=qty or len(bodies))
H4=[(4.75*cos(radians(a)),4.75*sin(radians(a))) for a in (45,135,225,315)]
CAP=[(16,20.5),(16,-20.5),(-16,20.5),(-16,-20.5)]
for n,v in dict(L1="215 mm",L2="175 mm",L3="160 mm",dM3="3.4 mm",dM4="4.5 mm",dM5="5.5 mm",dM6="6.6 mm").items(): cmd("parameters.add",name=n,expression=v)
O=F([0,0,0]); S=F([0,0,ZS])
AL,PA,ST=("6061-T6",2.70),("PA6-CF",1.18),("Steel",7.85)

# ---- joint cassette -------------------------------------------------
def big_mount(b,f,t0=35,t=6,cap=True,ear=3.3):   # ear: 3.3 = tapped M4, 5.6 = M4 heat-set insert
    #          # openings for a 65x30 servo in a wall n=t0..t0+t
    box(b,f,(-14,-15.5,t0-1),(53,15.5,t0+t+1),"cut")
    for u in (-18,57):
        for v in (-8.5,8.5): cyl(b,f,(u,v,t0-1),ear,t+2,"cut")
    if cap:
        for u,v in CAP: cyl(b,f,(u,v,t0-1),dM4,t+2,"cut")
def servo_big(b,f):
    box(b,f,(-13,-15,0),(52,15,48)); box(b,f,(-21.5,-15,31),(60.5,15,35)); cyl(b,f,(0,0,48),12,2); cyl(b,f,(0,0,50),25,7)
def servo_small(b,f):
    box(b,f,(-10,-10,0),(30,10,40.4)); box(b,f,(-17.25,-10,27.7),(37.25,10,30.2)); cyl(b,f,(0,0,40.4),10,1.6); cyl(b,f,(0,0,42),22,6.2)
def bearing(b,f,base,od,idd,w): cyl(b,f,base,od,w); cyl(b,f,(base[0],base[1],base[2]-1),idd,w+2,"cut")
def coupler(b,f,n0=57.0):
    cyl(b,f,(0,0,n0),30,3.5); cyl(b,f,(0,0,n0+3.5),18,1); cyl(b,f,(0,0,n0+4.5),15,13.5)
    for u,v in H4: cyl(b,f,(u,v,n0+8),2.5,11,"cut")
    for u,v in H4: cyl(b,f,(u*16/9.5,v*16/9.5,n0-1),2.5,5.5,"cut")
def drive_holes(b,f,n,t):
    for u,v in H4: cyl(b,f,(u,v,n-1),dM3,t+2,"cut")
def cap(b,f):
    cyl(b,f,(0,0,41),60,33); cyl(b,f,(0,0,40),36,21,"cut"); box(b,f,(-14.5,-16,40),(31,16,49),"cut")
    cyl(b,f,(0,0,60),24.1,11.5,"cut"); cyl(b,f,(0,0,70),21,5,"cut")
    for u,v in CAP: cyl(b,f,(u,v,40),dM4,35,"cut")
def b6802(tag,f,n0): 
    for i in (0,1): bearing(f"6802_{tag}{i+1}",f,(0,0,n0+5*i),24,15,5)

# ---- base -----------------------------------------------------------
J1=F([0,0,8])
cyl("P01",O,(0,0,0),226,8); box("P01",O,(-24,-18,-1),(63,18,9),"cut")
for i in range(6): a=radians(60*i+30); cyl("P01",O,(100*cos(a),100*sin(a),-1),"dM6",10,"cut")
SH=[(-48,32),(-48,-32),(56,32),(56,-32)]
for x,y in SH: cyl("P01",O,(x,y,-1),dM5,10,"cut")
cyl("P02",O,(0,0,8),226,8); cyl("P02",O,(0,0,16),176,96)
LOW=[45,135,225,315]; UP=[0,90,180,270]
cyl("P02",O,(0,0,7),156,106,"cut")
for zc,angs in ((72,LOW),(102,UP)):
    for a in angs:
        c,s=cos(radians(a)),sin(radians(a)); cyl("P02",O,(74.5*c,74.5*s,zc),18,8,"join",(c,s,0))
for zc,angs in ((72,LOW),(102,UP)):
    for a in angs:
        c,s=cos(radians(a)),sin(radians(a)); cyl("P02",O,(70*c,70*s,zc),8.2,22,"cut",(c,s,0))
for i in range(6): a=radians(60*i+30); cyl("P02",O,(100*cos(a),100*sin(a),7),"dM6",10,"cut")
box("P02",O,(-95,-16,16),(-70,16,40),"cut")
box("P03",O,(-56,-40,43),(64,40,49)); big_mount("P03",J1)
PS=[(50*cos(radians(a)),50*sin(radians(a))) for a in (139.2,-139.2)]
for x,y in PS: cyl("P03",O,(x,y,42),dM5,8,"cut")
for x,y in SH: cyl("P03",O,(x,y,42),dM5,8,"cut")
for i,(x,y) in enumerate(SH): cyl(f"SO35_{i+1}",O,(x,y,8),10,35)
for i,(x,y) in enumerate(PS): cyl(f"P22_{i+1}",O,(x,y,49),10,28)
servo_big("DS5160_J1",J1); cap("P04_J1",J1); coupler("P05_J1",J1); b6802("J1",J1,61.5)
k=0
for zc,angs in ((72,LOW),(102,UP)):
    for a in angs:
        k+=1; c,s=cos(radians(a)),sin(radians(a)); cyl(f"P06_{k}",O,(65*c,65*s,zc),8,23,"join",(c,s,0))
        b=f"608_R{k}"; cyl(b,O,(66*c,66*s,zc),22,7,"join",(c,s,0)); cyl(b,O,(65*c,65*s,zc),8,9,"cut",(c,s,0))
# ---- turret ---------------------------------------------------------
HB=[(42*cos(radians(a)),42*sin(radians(a))) for a in (45,135,225,315)]
cyl("P07",O,(0,0,83),150,8); drive_holes("P07",O,83,8)
cyl("P07",O,(50,0,82),6.0,10,"cut"); cyl("P07",O,(0,40,82),14,10,"cut")
cyl("P08",O,(0,0,91),100,23); cyl("P08",O,(0,0,90),30,25,"cut"); box("P08",O,(-7,0,90),(7,46,115),"cut")
cyl("P09",O,(0,0,114),176,8); cyl("P09",O,(0,0,113),18,10,"cut")
for b,z,h in (("P07",82,10),("P08",90,25),("P09",113,10)):
    for x,y in HB: cyl(b,O,(x,y,z),dM5,h,"cut")
for x in (-22,22):
    for y in (47,58,-47,-58): cyl("P09",O,(x,y,113),dM5,10,"cut")
cyl("PIN6_J1",O,(50,0,69),6,22)
aS=radians(-74.07); aA=radians(240.46); aT=radians(150.46)
for sd,sg in (("R",1),("L",-1)):
    f=F([0,sg*1.0,ZS],'-Z','+X','+Y' if sg>0 else '-Y'); b="P10"+sd
    box(b,f,(0,-44,35),(72,36,74)); cyl(b,f,(0,0,35),72,39)
    box(b,f,(-40,-38,41),(62,30,62),"cut"); big_mount(b,f,cap=False,ear=5.6)
    for x in (-15.1,7.1): cyl(b,f,(62,x,67),4.2,8,"cut")
    cyl(b,f,(0,0,60),24.1,11.5,"cut"); cyl(b,f,(0,0,70),21,5,"cut")
    for r,a in ((45,aS),(70,aA)): cyl(b,f,(-r*sin(a),r*cos(a),62),8.0,14,"cut")
    for x in (-22,22):
        for n in (46,57): cyl(b,f,(61,x,n),6.4,12,"cut",(1,0,0))
    cyl(b,f,(50,-50,51.5),16,100,"cut",(0,1,0))
    servo_big("DS51150_J2"+sd,f); coupler("P05_J2"+sd,f); b6802("J2"+sd,f,61.5)
    cyl("PIN8_S"+sd,f,(-45*sin(aS),45*cos(aS),62),8,21); cyl("PIN8_A"+sd,f,(-70*sin(aA),70*cos(aA),62),8,33)
# ---- upper arm ------------------------------------------------------
RODS=[(78,18),(78,-18),(117,18),(117,-18)]
def rods(b,y,h):
    for x,z in RODS: cyl(b,S,(x,y-1,z),dM5,h+2,"cut",(0,1,0))
for sd,y in (("R",76),("L",-82)):
    b="P11"+sd
    cyl(b,S,(0,y,0),60,6,"join",(0,1,0)); box(b,S,(0,y,-30),(60,y+6,30)); box(b,S,(50,y,-26),(125,y+6,26))
    u=(cos(aT),sin(aT)); v=(-u[1],u[0]); p=[(0,-8),(43,-8),(43,8),(0,8)]
    poly(b,{"origin":[0,y,ZS],"x_dir":[1,0,0],"y_dir":[0,0,-1]},[(a*u[0]+c*v[0],-(a*u[1]+c*v[1])) for a,c in p],6)
    cyl(b,S,(45*u[0],y,45*u[1]),16.6,6,"join",(0,1,0)); cyl(b,S,(45*u[0],y-1,45*u[1]),dM5,8,"cut",(0,1,0))
    for x,z in H4: cyl(b,S,(x,y-1,z),dM3,8,"cut",(0,1,0))
    cyl(b,S,(45,y-1,0),26,8,"cut",(0,1,0)); rods(b,y,6)
    b="P12"+sd; y0=49 if sd=="R" else -76
    box(b,S,(70,y0,-26),(125,y0+27,26)); box(b,S,(69,y0+4,-11),(126,y0+23,11),"cut"); rods(b,y0,27)
box("P13",S,(70,-43,-26),(125,43,26)); box("P13",S,(69,-37,-11),(126,37,11),"cut"); rods("P13",-43,86)
EE=F([E,0,ZS]); 
for b,y in (("P14",43),("P15",-49)):
    # box length follows L1
    n_[0]+=1; cmd("solid.box",length="L1-70",width=6,height=52,corner=[70,y,ZS-26],operation="new",body_name=b,name=f"{b}_{n_[0]}"); seen.add(b)
    cyl(b,EE,(0,y,0),52,6,"join",(0,1,0)); rods(b,y,6)
    for x in (-72,-40): cyl(b,EE,(x,y-1,0),26,8,"cut",(0,1,0))
for x,z in H4: cyl("P14",EE,(x,42,z),dM3,8,"cut",(0,1,0))
def stub(tag,x):
    f=F([x,-49,ZS],'+X','+Z','+Y'); b="P16_"+tag
    cyl(b,f,(0,0,-3),24,3); cyl(b,f,(0,0,0),8,14)
    for a in (90,210,330): cyl(b,f,(8*cos(radians(a)),8*sin(radians(a)),-4),dM3,5,"cut")
def stub_holes(b,x):
    f=F([x,-49,ZS],'+X','+Z','+Y'); cyl(b,f,(0,0,-1),8.0,8,"cut")
    for a in (90,210,330): cyl(b,f,(8*cos(radians(a)),8*sin(radians(a)),-1),2.5,8,"cut")
stub_holes("P15",E); stub("J3",E)
for x in (-44,-21.8): cyl("P15",EE,(x,-50,-20),2.5,8,"cut",(0,1,0))   # J3 park switch, tapped M3
# ---- forearm --------------------------------------------------------
J3=F([E,-32,ZS],'+X','+Z','+Y'); J4=F([W,-32,ZS],'-X','+Z','+Y'); WW=F([W,0,ZS])
for b,y,t in (("P17",3,6),("P18",-42,9.5)):
    n_[0]+=1; cmd("solid.box",length="L2",width=t,height=60,corner=[E,y,ZS-30],operation="new",body_name=b,name=f"{b}_{n_[0]}"); seen.add(b)
    for f in (EE,WW): cyl(b,f,(0,y,0),60,t,"join",(0,1,0))
SP=[(69,25),(69,-25),(106,25),(106,-25)]
big_mount("P17",J3); big_mount("P17",J4); cyl("P17",EE,(87.5,2,0),32,8,"cut",(0,1,0))
for f in (EE,WW): cyl("P18",f,(0,-43,0),22.05,8,"cut",(0,1,0)); cyl("P18",f,(0,-36,0),18,5,"cut",(0,1,0))
for x in (45,87.5,130): cyl("P18",EE,(x,-43,0),36,12,"cut",(0,1,0))
p3=[(32,0),(32*cos(radians(45)),32*sin(radians(45)))]; q=radians(146.4); p4=[(32*cos(q),32*sin(q)),(32*cos(q),-32*sin(q))]
for f,ps,t in ((EE,p3,"J3"),(WW,p4,"J4")):
    for i,(x,z) in enumerate(ps): cyl("P18",f,(x,-43,z),6.0,12,"cut",(0,1,0)); (lambda e: cyl(f"PIN6_{t}{i+1}",f,(x,-49-e,z),6,15+e,"join",(0,1,0)))(6 if (t,i)==("J3",0) else 0)
box("P19",EE,(64,-32.5,-30),(111,3,30)); box("P19",EE,(63,-28,-19),(112,-2,19),"cut")
for b,y,h in (("P17",2,8),("P18",-43,12),("P19",-35,39)):
    for x,z in SP: cyl(b,EE,(x,y,z),dM4,h,"cut",(0,1,0))
servo_big("DS51150_J3",J3); servo_big("DS5160_J4",J4)
for t,f in (("J3",J3),("J4",J4)):
    cap("P04_"+t,f); coupler("P05_"+t,f); b6802(t,f,61.5)
    o=EE if t=="J3" else WW; b="608_"+t; cyl(b,o,(0,-42,0),22,7,"join",(0,1,0)); cyl(b,o,(0,-43,0),8,9,"cut",(0,1,0))
# ---- wrist ----------------------------------------------------------
J5=F([W+"+32",0,ZS],'+Y','+Z','+X'); b="P20"
for y in (43,-49): cyl(b,WW,(0,y,0),44,6,"join",(0,1,0)) ; box(b,WW,(0,y,-22),(68.2,y+6,22))
box(b,WW,(62.2,-49,-22),(68.2,49,22))
for z in (1,-1): pass
box(b,J5,(-10.5,-10.5,29),(30.5,10.5,37),"cut")
for u in (-14.75,34.75):
    for v in (-5,5): cyl(b,J5,(u,v,29),4.2,8,"cut")
RC=[(12,18),(-12,18),(12,-18),(-12,-18)]
for u,v in RC: cyl(b,J5,(u,v,29),dM3,8,"cut")
for x,z in H4: cyl(b,WW,(x,42,z),dM3,8,"cut",(0,1,0))
stub_holes(b,W); stub("J4",W)
b="P21"; cyl(b,J5,(0,0,36.2),54,29); cyl(b,J5,(0,0,35),33,17.2,"cut"); box(b,J5,(-11,-10.8,35),(30,10.8,41),"cut")
cyl(b,J5,(0,0,51),24.1,11.7,"cut"); cyl(b,J5,(0,0,61),21,5,"cut")
for u,v in RC: cyl(b,J5,(u,v,35),4.2,13,"cut")
cyl("RING",J5,(0,0,61.2),43,4.8); cyl("RING",J5,(0,0,60),33,8,"cut")
cmd("solid.combine",target="P21",tools=["RING"],operation="cut",name="P21_groove")
h=49; pts=[(22.5*cos(radians(a)),22.5*sin(radians(a))) for a in range(270-h,270+h+1,7)]+[(15.4*cos(radians(a)),15.4*sin(radians(a))) for a in range(270+h,270-h-1,-7)]
poly(b,{"origin":[W+"+93.2",0,ZS],"x_dir":[0,1,0],"y_dir":[0,0,1]},pts,4)
servo_small("DS3235_J5",J5); coupler("P05_J5",J5,48.2); b6802("J5",J5,52.7)
f=F(J5.o,'+Y','+Z','+X'); b="P23"; cyl(b,f,(0,0,66.2),44,6); drive_holes(b,f,66.2,6)
for u,v in H4: cyl(b,f,(u,v,69),5.7,4,"cut")
r=15/sqrt(2)
for u in (r,-r):
    for v in (r,-r): cyl(b,f,(u,v,65),3.3,8,"cut")
cyl(b,f,(0,19,65),4.0,8,"cut"); cyl("PIN4_J5",f,(0,19,62.2),4,10)
# ---- gripper --------------------------------------------------------
g=F([G,0,ZS]); b="P24"
box(b,g,(0,-20,-18),(6,20,21.5)); box(b,g,(0,-24,4.2),(44,42,21.5))
box(b,g,(12.5,-10.5,3),(33.5,30.5,14.8),"cut"); cyl(b,g,(23,0,14),27,9,"cut")
for y in (r,-r):
    for z in (r,-r): cyl(b,g,(-1,y,z),dM4,8,"cut",(1,0,0)); 
    cyl(b,g,(6,y,r),8.2,40,"cut",(1,0,0))
for y in (-14.75,34.75):
    for x in (18,28): cyl(b,g,(x,y,3),4.2,11,"cut")
CV=[(16,19),(30,19),(16,-19),(30,-19)]
for x,y in CV: cyl(b,g,(x,y,15.5),4.2,7,"cut")
JG=F([G+"+23",0,ZS-26],'+Y','+X','+Z'); servo_small("DS3235_G",JG)
b="P25"; box(b,g,(2,-24,21.5),(44,24,39.5))
box(b,g,(6.3,-25,20),(12.4,25,30.7),"cut"); box(b,g,(33.6,-25,20),(39.7,25,30.7),"cut")
cyl(b,g,(23,0,20),27.6,11.2,"cut"); cyl(b,g,(23,0,30),22.05,8.5,"cut"); cyl(b,g,(23,0,38),12,3,"cut")
for x,y in CV: cyl(b,g,(x,y,20),dM3,21,"cut")
m,N=1.0,24; rp,rb,ra,rf=12.0,12*cos(radians(20)),12.9,10.75; inv=lambda a:tan(a)-a
half=pi/(2*N)-0.04/rp
def flank(rr): return half+inv(radians(20))-(inv(acos(rb/rr)) if rr>rb else 0)
gp=[]
for i in range(N):
    a0=2*pi*i/N; rs=[rf,rb,11.7,12.0,12.45,ra]
    for rr in rs: gp.append((rr*cos(a0-flank(rr)),rr*sin(a0-flank(rr))))
    for rr in rs[::-1]: gp.append((rr*cos(a0+flank(rr)),rr*sin(a0+flank(rr))))
poly("P26",{"origin":[G+"+23",0,ZS+22.4],"x_dir":[1,0,0],"y_dir":[0,1,0]},gp,8)
cyl("P26",g,(23,0,30.4),8,7.6)
for u,v in H4: cyl("P26",g,(23+u*16/9.5,v*16/9.5,21),3.2,11,"cut")
bearing("608_G",F([G+"+23",0,ZS]),(0,0,31.4),22,8,7)
def rack(b,s):
    # s=+1: rear rack, +Y finger ; s=-1: front rack, -Y finger (180 deg turn about pinion axis, then finger differs)
    t=tan(radians(20)); w=pi/4-0.05; pts=[]
    for i in range(-11,12):
        c=(i+.5)*pi
        pts+=[(-1.15,c-w-1.15*t),(0.9,c-w+0.9*t),(0.9,c+w-0.9*t),(-1.15,c+w+1.15*t)]
    pr=[(-4.5,-36.5),(-1.15,-36.5)]+pts+[(-1.15,44),(-4.5,44)]
    poly(b,{"origin":[G+"+23",0,ZS+22],"x_dir":[1,0,0],"y_dir":[0,1,0]},[(s*(x-12),s*y) for x,y in pr],8)
    x0=6.5 if s>0 else 34.0
    box(b,g,(x0,s*38,22),(60,s*44,30)); box(b,g,(45,s*0.5,22),(60,s*44,30)); box(b,g,(45,s*0.5,-10),(67,s*10.5,30))
rack("P27",1); rack("P28",-1)
# ---- electronics box + cable clip -----------------------------------
o=F([-370,-80,0]); b="P29"; box(b,o,(0,0,0),(220,160,65)); box(b,o,(3,3,3),(217,157,66),"cut")
for x in (8,212):
    for y in (8,152): cyl(b,o,(x,y,3),10,62); cyl(b,o,(x,y,50),4.2,16,"cut")
for i in range(6): box(b,o,(40+22*i,-1,20),(46+22*i,4,50),"cut")
for y in (30,60,90,120): cyl(b,o,(210,y,30),12.5,12,"cut",(1,0,0))
cyl(b,o,(-1,40,30),16.2,6,"cut",(1,0,0)); cyl(b,o,(-1,75,30),16.2,6,"cut",(1,0,0)); cyl(b,o,(-1,115,30),20.2,6,"cut",(1,0,0))
b="P30"; box(b,o,(0,0,65),(220,160,68)); cyl(b,o,(45,115,64),22.4,6,"cut"); cyl(b,o,(90,115,64),16.2,6,"cut"); cyl(b,o,(120,115,64),8.2,6,"cut")
for x in (8,212):
    for y in (8,152): cyl(b,o,(x,y,64),dM3,6,"cut")
b="P31"; o=F([-130,100,0]); box(b,o,(0,0,0),(24,10,11)); cyl(b,o,(7,-1,6),7.4,12,"cut",(0,1,0)); box(b,o,(5,-1,7),(9,11,12),"cut"); box(b,o,(14,-1,4),(25,11,12),"cut"); cyl(b,o,(19,5,-1),dM3,6,"cut")
# fillets on load paths
cmd("solid.fillet",edges=[[215+175+62.2,y,ZS] for y in (43,-43)],radius=5,name="P20_fillet",body="P20")
_c,_s=cos(radians(10)),sin(radians(10)); cmd("solid.fillet",edges=[[88*_c,88*_s,16]],radius=5,name="P02_fillet",body="P02")
g0=215+175+104.2
cmd("solid.fillet",edges=[[g0+6,0,ZS+4.2]],radius=3,name="P24_fillet",body="P24")
for bb,sg,xx in (("P27",1,45),("P28",-1,45)):
    cmd("solid.fillet",edges=[[g0+xx,sg*38,ZS+26]],radius=4,name=bb+"_fillet",body=bb); cmd("solid.fillet",edges=[[g0+52,sg*10.5,ZS+22]],radius=4,name=bb+"_fillet2",body=bb)

GR=[("Base",["P01","P02","P03","P22","SO35","DS5160_J1","P04_J1","P06","608_R","6802_J1"]),
("Turret",["P05_J1","P07","P08","P09","PIN6_J1","P10","DS51150_J2","6802_J2","PIN8"]),
("UpperArm",["P05_J2","P11","P12","P13","P14","P15","P16_J3"]),
("Forearm",["P05_J3","P17","P18","P19","PIN6_J3","PIN6_J4","DS51150_J3","DS5160_J4","P04_J3","P04_J4","6802_J3","6802_J4","608_J3","608_J4"]),
("Wrist",["P05_J4","P16_J4","P20","P21","DS3235_J5","6802_J5"]),
("Tool",["P05_J5","P23","PIN4","P24","P25","DS3235_G","608_G"]),("Pinion",["P26"]),("FingerR",["P27"]),("FingerL",["P28"]),("Electronics",["P29","P30","P31"])]
bodies=[b for b in dict.fromkeys(list(dict.fromkeys(c["params"].get("body_name") for c in C if c["params"].get("body_name")))) if b!="RING"]
groups={}
for gname,pre in GR: groups[gname]=[b for b in bodies if any(b.startswith(p) for p in pre)]
flat=[b for v in groups.values() for b in v]; assert sorted(flat)==sorted(bodies),(set(bodies)^set(flat),len(flat),len(bodies))
json.dump(groups,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"groups.json"),"w"))
def color(b):
    if b[0]=="P" and b[1].isdigit():
        k=b[1:3]; return "#c4c9d0" if k in("01","03","05","07","09","11","14","15","16","17","18","23","06","22") else ("#e2632b" if k in("12","13","19","20","21","04","24","25","27","28") else "#33383f")
    return "#17181a" if b.startswith("DS") else "#8a9099"
col={}
for b in bodies: col.setdefault(color(b),[]).append(b)
for c,bs in col.items(): cmd("appearance.assign",bodies=bs,color=c)
json.dump({"commands":C},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"arm.json"),"w"))
print(len(C),"commands",len(bodies),"bodies")
