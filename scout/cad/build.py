"""Stock-counting robot: a camera mast that the shelf robot picks up and carries like a shelf, reading bin labels as it drives the aisles.
The mast stands on its own feet when it isn't in use. Built on the shelf robot's own model; C15 (lifting pad) and C16 (feet) are the same printed parts."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); R=H+'/../..'; sys.path[:0]=[R+'/common/cad',R+'/cart']
from kit import *; from cart_layout import *
D=Kit(); g=json.load(open(R+'/cart/cad/groups.json')); shelf=set(g['shelf'])
sk={}; keep=lambda b:b not in shelf or b=='C15' or b.startswith(('LEG_','C16'))
for c in json.load(open(R+'/cart/cad/cart.json'))['commands']:
    p=c['params']; b=p.get('body_name') or (p.get('targets') or [''])[0]
    if c['command']=='sketch.create': cur=p['name']; sk[cur]=[c]; continue
    if c['command'] in('sketch.line','sketch.finish'): sk[cur].append(c); continue
    if not b or not keep(b) or c['command']=='appearance.assign': continue
    if c['command'] in('solid.extrude','solid.revolve') and p['sketch'] in sk: D.C+=sk.pop(p['sketch'])
    D.C.append(c); b not in D.seen and D.seen.append(b)
base=list(D.seen); CART=[b for b in base if b not in shelf]; [D.world(b) for b in CART]; S0=SHELF-20
D.C=[c for c in D.C if not((c['params'].get('body_name') or (c['params'].get('targets') or [''])[0]).startswith('LEG_'))]; D.seen=[b for b in D.seen if not b.startswith('LEG_')]
for a in(1,-1):
    for c in(1,-1): D.bar(f"LEG_{'FB'[a<0]}{'LR'[c<0]}",a*S0,a*SHELF,c*S0,c*SHELF,8,182)
Z=182.
for a,n in((1,'F'),(-1,'B')): D.bar(f'BASE_X{n}',a*S0,a*SHELF,-S0,S0,Z,Z+20) if 0 else D.bar(f'BASE_{n}',min(a*S0,a*SHELF),max(a*S0,a*SHELF),-S0,S0,Z-20,Z)
for c,n in((1,'L'),(-1,'R')): D.bar(f'BEAM_{n}',-SHELF,SHELF,c*80-10,c*80+10,Z,Z+20)
for c,n in((1,'L'),(-1,'R')):
    for a,m in((1,'F'),(-1,'B')): D.bar(f'TOP_{m}{n}',min(a*S0,a*SHELF),max(a*S0,a*SHELF),c*90,c*SHELF,Z,Z+20) if 0 else None
MT=1500.; D.bar('MAST_L',-10,10,30,50,Z+26,MT); D.bar('MAST_R',-10,10,-50,-30,Z+26,MT)
D.b('DECK',-150,150,-150,150,Z+20,Z+26); D.metal.append('DECK'); D.bar('MASTTOP',-10,10,-30,30,MT-20,MT)
# S01 mast foot, S02 brace shoe
for s,n in((1,'L'),(-1,'R')):
    b=f'S01_{n}'; D.b(b,-45,45,s*22,s*80,Z+26,Z+34); D.b(b,-18,18,s*22,s*58,Z+34,Z+106); D.b(b,-10.2,10.2,s*29.8,s*50.2,Z+25,Z+107,"cut")
    for a in(1,-1): D.vpoly(b,[(0,0),(26,0),(0,60)],(a*18,s*40,Z+34),(a,0),8)
    for x in(-36,36):
        for y in(29,72): D.c(b,(x,s*y,Z+25),'+z',5.4,0,10,"cut")
    for z in(Z+54,Z+90): D.c(b,(-19,s*40,z),'+x',5.4,0,9,"cut"); D.c(b,(10,s*40,z),'+x',5.4,0,9,"cut"); D.c(b,(0,s*59,z),'-y' if s>0 else '+y',5.4,0,9,"cut")
# S03 camera heads look out to both sides of the aisle. Light bars above and below stop the labels glaring
CAM=[]; hz=[330,665,1000,1350]
for k,z in enumerate(hz):
    for s,n in((1,'L'),(-1,'R')):
        b=f'S03_{k}{n}'; D.b(b,-35,35,s*50,s*55,z-22,z+22); D.b(b,-35,-31,s*55,s*78,z-22,z+22); D.b(b,31,35,s*55,s*78,z-22,z+22); D.b(b,-31,31,s*55,s*78,z-22,z-18); D.b(b,-31,31,s*55,s*78,z+18,z+22); [D.c(b,(0,s*49,z+v),'+y' if s>0 else '-y',5.4,0,8,"cut") for v in(-14,14)]; [D.c(b,(u,s*62,z+17),'+z',5.0,0,8,"cut") for u in(-20,20)]
        for u in(-1,1): D.c(b,(u*15,s*55,z-13 if u<0 else z+13),'+y' if s>0 else '-y',6,0,17)
        for u in(-1,1): D.c(b,(u*15,s*60,z-13 if u<0 else z+13),'+y' if s>0 else '-y',2.2,0,13,"cut")
        c=f'CAMERA_{k}{n}'; D.b(c,-19,19,s*72.2,s*74,z-17,z+17); D.c(c,(0,s*74,z),'+y' if s>0 else '-y',14,0,16); D.dark.append(c); CAM.append(c)
        f=f'S04_{k}{n}'; D.b(f,-35,35,s*78,s*80.5,z-22,z+22); D.c(f,(0,s*77,z),'+y' if s>0 else '-y',19,0,5,"cut"); [D.c(f,(u,s*77,v),'+y' if s>0 else '-y',2.6,0,5,"cut") for u,v in((-33,z-20),(33,z-20),(-33,z+20),(33,z+20))]
for k,z in enumerate((475,825,1175)):
    for s,n in((1,'L'),(-1,'R')):
        b=f'S05_{k}{n}'; D.b(b,-14,14,s*50,s*54,z-30,z+30); D.b(b,-9,9,s*54,s*64,z-9,z+9); [D.c(b,(0,s*49,z+v),'+y' if s>0 else '-y',5.4,0,7,"cut") for v in(-22,22)]; D.c(b,(0,s*65,z),'-y' if s>0 else '+y',4.2,0,12,"cut")
        l=f'LIGHT_{k}{n}'; D.b(l,-110,110,s*64,s*72,z-9,z+9); D.metal.append(l)
# S06 electronics box with lid on the deck behind the mast; battery opposite, to keep the weight low and central
b='S06'; D.b(b,-146,-50,-65,65,Z+26,Z+71); D.b(b,-143,-53,-62,62,Z+29,Z+72,"cut"); P4=[(x,y) for x in(-136,-88) for y in(-33,33)]; [D.c(b,(x,y,Z+29),'+z',6,0,5) for x,y in P4]; [D.c(b,(x,y,Z+30),'+z',2.2,0,5,"cut") for x,y in P4]; [D.c(b,(x,y,Z+29),'+z',7,0,41) for x in(-139,-57) for y in(-58,58)]; [D.c(b,(x,y,Z+40),'+z',2.6,0,32,"cut") for x in(-139,-57) for y in(-58,58)]; [D.c(b,(-49,y,Z+48),'-x',12,0,5,"cut") for y in(-30,0,30)]; [D.c(b,(x,y,Z+25),'+z',4.4,0,5,"cut") for x in(-125,-70) for y in(-40,40)]
D.b('BALLAST_F',95 if 0 else -45,45,84,148,Z+26,Z+36); D.b('BALLAST_B',-45,45,-148,-84,Z+26,Z+36); D.metal+=['BALLAST_F','BALLAST_B']
b='S07'; D.b(b,-146,-50,-65,65,Z+71,Z+74); [D.c(b,(x,y,Z+70),'+z',3.2,0,5,"cut") for x in(-139,-57) for y in(-58,58)]; [D.b(b,x-1.5,x+1.5,-35,35,Z+70,Z+75,"cut") for x in range(-120,-75,8)]
D.b('PI',-140,-82,-44,44,Z+34,Z+50); D.dark.append('PI'); D.b('MASTBATTERY',55,143,-55,55,Z+29,Z+79); D.dark.append('MASTBATTERY')
b='S08'; D.b(b,50,148,-60,60,Z+26,Z+29); [D.b(b,x0,x1,y0,y1,Z+26,Z+51) for x0,x1,y0,y1 in((50,54.5,-60,60),(143.5,148,-60,60),(50,148,55.5,60),(50,148,-60,-55.5))]; [D.b(b,49,149,y-10,y+10,Z+35,Z+39,"cut") for y in(-25,25)]; [D.c(b,(x,y,Z+25),'+z',4.4,0,5,"cut") for x in(75,123) for y in(-45,45)]
for x,m in((230,'F'),(-230,'B')):
    for s,n in((1,'L'),(-1,'R')): b=f'S02_{m}{n}'; D.b(b,x-10,x+10,s*66,s*70,Z-20,Z+20); D.b(b,x-10,x+10,s*40 if 0 else s*52,s*66,Z,Z+4); D.c(b,(x,s*65,Z+10),'+y' if s>0 else '-y',5.4,0,7,"cut"); D.c(b,(x,s*59,Z-1),'+z',5.4,0,6,"cut"); D.b(b,x-10,x+10,s*66,s*70,Z-20,Z,"cut")
for b,f,o in(('S01_L','S01_mast_foot_x2','-Z'),('S02_FL','S02_corner_bracket_x4','-Z' if 0 else '+X'),('S03_0L','S03_camera_housing_x8','-Y'),('S04_0L','S04_camera_cover_x8','+Y'),('S05_0L','S05_light_bracket_x6','-Y'),('S06','S06_electronics_box','-Z'),('S07','S07_box_lid','-Z'),('S08','S08_battery_tray','-Z')): D.out(b,f,o)
D.meant+=[]; P=[b for b in D.seen if b[0]=='S' and b[1:3].isdigit()]
D.finish(H,'stock_counting_mast',second=[],colors={"#e07b1a":P+[b for b in CART if b[:3] in('C12','C13')],"#3b4048":['C15']+[b for b in D.seen if b[:3]=='C16']+[b for b in CART if b[0]=='C' and b[:3] not in('C12','C13')]})
