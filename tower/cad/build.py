"""Mini storage tower: 30 bins in a rack, served by the bin lift's own frame made wider. Uses the bin lift's printed parts L01 to L13 unchanged. python binlift/cad/build.py first."""
import sys,os,json,copy; H=os.path.dirname(os.path.abspath(__file__)); R=H+'/../..'; sys.path[:0]=[R+'/common/cad',R+'/binlift']
from kit import *; from layout import *
D=Kit(); W=122.; COL=[-244.,-122.,0.,122.,244.]; LEV=[208.+100*i for i in range(6)]
src=json.load(open(R+'/binlift/cad/model.json'))['commands']; J=json.load(open(R+'/binlift/cad/bodies.json')); C=set(J['context'])
side=lambda b:1 if b.endswith('_L') or b in('L04','ZMOTOR','ZPULLEY_M','L12','YIDLER') else -1 if b.endswith('_R') or b in('L11','YMOTOR','YPULLEY') else 0
BARS=('TOPBAR','MIDBAR','MOTORBAR','BEAM','YRAIL'); sk={}
for c in src:
    p=c['params']; b=p.get('body_name') or (p.get('targets') or [''])[0]
    if c['command']=='sketch.create': cur=p['name']; sk[cur]=[c]; continue
    if c['command'] in('sketch.line','sketch.finish'): sk[cur].append(c); continue
    if not b or b in C or c['command']=='appearance.assign': continue
    c=copy.deepcopy(c); p=c['params']; d=side(b)*W
    if c['command']=='solid.extrude': D.C+=sk[p['sketch']]
    elif 'corner' in p:
        if b in BARS: p['corner'][1]-=W; p['width']+=2*W
        else: p['corner'][1]+=d
    else: p['base'][1]+=d
    D.C.append(c); b not in D.seen and D.seen.append(b)
shared=[b for b in D.seen if b[0]=='L' and b[1:3].isdigit()]; D.metal=[b for b in D.seen if b not in shared and 'MOTOR' not in b or b=='MOTORBAR']; D.dark=[b for b in D.seen if 'MOTOR' in b and b!='MOTORBAR']
# rack
X0,X1=EDGE-140,EDGE; Y=305.
for s,n in((1,'L'),(-1,'R')):
    for x,m in((X0,'B'),(X1-20,'F')): D.bar(f'UP_{m}{n}',x,x+20,s*Y,s*(Y+20),0,800); D.bar(f'OUT_{m}{n}',x,x+20,s*(Y+20),s*412,0,20)
    D.bar(f'FLOOR_{n}',X0,350,s*412,s*432,0,20)
for i,z in enumerate(LEV):
    for x,m in((X0,'B'),(X1-20,'F')): D.bar(f'CROSS_{i}{m}',x,x+20,-Y,Y,z-26,z-6)
    D.b(f'BOARD_{i}',X0,X1,-Y,Y,z-6,z)
# T01 divider keeps neighbouring bins apart, pointed at the front so bins steer into place. T02 bracket holds a cross rail to its upright. T03 joins the floor bars
def divider(b,y,z): D.poly(b,[(X0+4,y-6),(X1-45,y-6),(X1-4,y-1.5),(X1-4,y+1.5),(X1-45,y+6),(X0+4,y+6)],z,14); [D.c(b,(x,y,z),'+z',3.4,-1,15,"cut") for x in(X0+20,X1-60)]
def bracket(b,x,s,z):
    D.b(b,x,x+20,s*(Y-4),s*Y,z-60,z-26); D.b(b,x,x+20,s*(Y-34),s*Y,z-30,z-26); D.b(b,x+8,x+12,s*(Y-20),s*Y,z-46,z-26); D.c(b,(x+10,s*Y,z-52),'-y' if s>0 else '+y',5.4,-1,6,"cut"); D.c(b,(x+10,s*(Y-27),z-31),'+z',5.4,-1,6,"cut")
n=0
for i,z in enumerate(LEV):
    for k in range(4): divider(f'T01_{i}{k}',(COL[k]+COL[k+1])/2,z)
    for x in(X0,X1-20):
        for s in(1,-1): bracket(f'T02_{n}',x,s,z); n+=1
for s,m in((1,'L'),(-1,'R')):
    for x,q in((X0,'B'),(X1-20,'F')):
        b=f'T03_{q}{m}'; D.b(b,x,x+60,s*412,s*432,20,25); D.b(b,x,x+20,s*372,s*432,20,25); [D.c(b,(u,s*v,20),'+z',5.4,-1,6,"cut") for u,v in((x+10,382),(x+10,422),(x+50,422))]
_b=[c['params'] for c in D.C if c['command']=='solid.cylinder' and c['params'].get('body_name')=='YIDLER'][0]; D.c('YIDLER',tuple(_b['base']),'+z',5,-9,20)
# bins
BINS=[]
for i,z in enumerate(LEV):
    for k,y in enumerate(COL):
        if i==1 and k==2: x,zz=TRAY_X,LEVELS[1]-STEP
        else: x,zz=BIN_X+42,z
        b=f'BIN_{i}{k}'; D.b(b,x-60,x+60,y-52,y+52,zz,zz+50); D.b(b,x-60+WALL,x+60-WALL,y-52+WALL,y+52-WALL,zz+WALL,zz+51,"cut"); BINS.append(b); D.world(b)
D.out('T01_00','T01_divider_x24','-Z'); D.out('T02_0','T02_rail_bracket_x24','+X'); D.out('T03_BL','T03_floor_plate_x4','-Z')
P0=J['poses']; po={}
for n,(y,z) in {'low left':(244,204),'low right':(-244,204),'top left':(244,722),'top right':(-244,722)}.items(): m=P0['bottom left']['move']; po[n]={'move':[[[b for b in m[0][0] if b in D.seen]+['BIN_12'],(0,y,0)],[[b for b in m[1][0] if b in D.seen]+['BIN_12'],(0,0,z-348)]],'skip':[]}
m=P0['reach into top shelf']['move'][0]; po['reach in']={'move':[[[b for b in m[0] if b in D.seen],(-54*pi,0,0)],[[b for b in P0['bottom left']['move'][1][0] if b in D.seen],(0,0,LEV[1]+14-348)]],'skip':BINS}
D.color("#3b4048",[b for b in shared if b[:3] not in('L05','L09','L10')]); T=[b for b in D.seen if b[0]=='T' and b[1:3].isdigit()]
D.finish(H,'storage_tower',poses=po,colors={"#e07b1a":T+['L05','L09','L10'],"#2f5f9e":BINS,"#d9c39a":[f'BOARD_{i}' for i in range(6)]})
