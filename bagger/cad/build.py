"""Counting and bagging machine: a slotted disc carries small parts from a hopper, one per slot, past a light gate and into a bag; a heated bar seals the bag. For screws, nuts and other small shop parts."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../common/cad']
from kit import *
D=Kit(); DZ=420.; R=80.; DR=62.                             # disc plate top; disc radius; slot circle
for s,n in((1,'R'),(-1,'L')):
    for y,m in((-110,'F'),(110,'B')): D.bar(f'POST_{m}{n}',s*110,s*130,y-10,y+10,20,DZ-26)
    D.bar(f'FOOT_{n}',s*110,s*130,-150,170,0,20); D.bar(f'TOP_{n}',s*110,s*130,-120,120,DZ-26,DZ-6); D.bar(f'MID_{n}',s*110,s*130,-100,100,200,220)
for y,n in((-120,'F'),(100,'B')): D.bar(f'CROSS_{n}',-110,110,y,y+20,DZ-26,DZ-6)
D.bar('LOWBAR',-110,110,100,120,20,40); D.bar('SEALBAR',-110,110,30,50,200,220) if 0 else None
# G01 plate under the disc, with one drop hole at the front
b='G01'; D.b(b,-120,120,-118,118,DZ-6,DZ); D.c(b,(0,-DR,DZ-7),'+z',22,0,8,"cut"); D.nema_holes(b,(0,0,DZ-6),'+z',6); [D.c(b,(s*120 if 0 else s*114,y,DZ-7),'+z',5.4,0,8,"cut") for s in(1,-1) for y in(-80,0,80)]
D.nema('DISCMOTOR',(0,0,DZ-6),'+z',40,18)
b='G02'; D.c(b,(0,0,DZ+.6),'+z',2*R,0,6); [D.c(b,(DR*cos(radians(a)),DR*sin(radians(a)),DZ),'+z',15,0,8,"cut") for a in range(30,391,30)]; D.c(b,(0,0,DZ+6.6),'+z',22,0,10); D.c(b,(0,0,DZ),'+z',5.1,0,18,"cut"); D.c(b,(0,0,DZ+12),'+x',3,0,12,"cut")
# G03 guard ring round the disc carries the hopper and the brush
b='G03'; D.c(b,(0,0,DZ),'+z',2*R+16,0,16); D.c(b,(0,0,DZ-1),'+z',2*R+2,0,18,"cut"); [D.b(b,s*(R+6),s*(R+26),y-10,y+10,DZ,DZ+6) for s in(1,-1) for y in(-14,14)]; [D.c(b,(s*(R+18),y,DZ-1),'+z',4.4,0,8,"cut") for s in(1,-1) for y in(-14,14)]
# G04 hopper: parts pile up over the back of the disc only
b='G04'; D.b(b,-56,56,14,54,DZ+9,DZ+90); D.b(b,-53,53,17,51,DZ+8,DZ+91,"cut"); [D.b(b,s*56,s*(R+8),20,40,DZ+16,DZ+20) for s in(1,-1)]; [D.c(b,(s*(R+3),30,DZ+15),'+z',3.4,0,6,"cut") for s in(1,-1)]
# G05 wiper holds a strip of brush just above the slots, so only what is in a slot gets through
b='G05'; D.b(b,-(R+7),-30,-6,2,DZ+16,DZ+21); D.b(b,-R+4,-30,-6,-1,DZ+10,DZ+16); D.c(b,(-(R+4),-2,DZ+15),'+z',3.4,0,7,"cut"); 
# G06 drop chute with a light gate across it: sender one side, receiver the other
b='G06'; D.c(b,(0,-DR,DZ-60),'+z',30,0,54); D.b(b,-28,28,-DR-15,-DR+15,DZ-12,DZ-6); D.b(b,-26,26,-DR-7,-DR+7,DZ-44,DZ-30); D.c(b,(0,-DR,DZ-61),'+z',22,0,56,"cut"); D.c(b,(-27,-DR,DZ-37),'+x',5.2,0,54,"cut"); [D.c(b,(s*22,-DR,DZ-13),'+z',3.4,0,8,"cut") for s in(1,-1)]; [D.c('G01',(s*22,-DR,DZ-7),'+z',2.8,0,8,"cut") for s in(1,-1)]
for s,n in((1,'R'),(-1,'L')): D.c(f'GATE_{n}',(s*(16 if 0 else 13),-DR,DZ-37),'+x' if s>0 else '-x',5,0,9); D.dark.append(f'GATE_{n}')
# G07 funnel: the bag's mouth hangs on its flat nose, held by two spring fingers
b='G07'; D.b(b,-34,34,-DR-17,-DR+17,300,306); D.b(b,-30,30,-DR-9,-DR+9,268,300); D.b(b,-28,28,-DR-7,-DR+7,267,296,"cut"); D.c(b,(0,-DR,306),'+z',44,0,40); D.c(b,(0,-DR,296),'+z',40,0,51,"cut") if 0 else D.c(b,(0,-DR,322),'+z',40,0,25,"cut"); D.c(b,(0,-DR,308),'+z',30,0,15,"cut"); D.b(b,-15,15,-DR-7,-DR+7,295,309,"cut")
D.holes(b,(0,-DR,299),'+z',[(u,v) for u in(-29,29) for v in(-11,11)],3.4,0,8)
for s,n in((1,'R'),(-1,'L')):                                # G13 arms hang the funnel from the frame
    D.bar(f'FUNNELBAR_{n}',s*110,s*130,-100,100,280,300); b=f'G13_{n}'; D.b(b,s*23,s*130,-DR-17,-DR+17,306,312); D.b(b,s*110,s*130,-DR-17,-DR+17,300,306); D.c(b,(s*120,-DR,299),'+z',5.4,0,14,"cut"); D.holes(b,(s*29,-DR,305),'+z',[(0,-11),(0,11)],3.4,0,8)
D.b('BAG',-38,38,-DR-10.2,-DR-9.2,120,290); D.b('BAG',-38,38,-DR+9.2,-DR+10.2,120,290); D.b('BAG',-38,38,-DR-10.2,-DR+10.2,119,120); D.b('BAG',-39,-38,-DR-10.2,-DR+10.2,119,290); D.b('BAG',38,39,-DR-10.2,-DR+10.2,119,290); D.world('BAG')
# G08 fixed anvil and G09 moving sealing bar close across the bag below the funnel
D.bar('SEALFRAME',-110,110,-DR+48,-DR+68,200,220); b='G08'; D.b(b,-55,55,-DR+22,-DR+28,226,250); D.b(b,-55,55,-DR+28,-DR+68,220,226) ; D.b(b,-55,55,-DR+22,-DR+28,220,226); [D.c(b,(x,-DR+58,219),'+z',5.4,0,8,"cut") for x in(-40,40)]; D.b('ANVIL',-50,50,-DR+19,-DR+22,232,246); D.metal.append('ANVIL')
D.bar('SEALFRONT',-110,110,-150,-130,200,220) if 0 else None
for s,n in((1,'R'),(-1,'L')): D.rail(f'SEALRAIL_{n}',(s*120,-98 if 0 else -148,240),'y',100) if 0 else None
for s,n in((1,'R'),(-1,'L')): D.c(f'ROD_{n}',(s*70,-DR+28.1 if 0 else -DR+30,238),'-y',8,0,120) if 0 else D.c(f'ROD_{n}',(s*70,-DR+34,238),'-y',8,0,122); D.metal.append(f'ROD_{n}'); D.b('G08',s*55,s*80,-DR+22,-DR+34,226,250); D.c('G08',(s*70,-DR+21,238),'+y',8.1,0,14,"cut")
b='G09'; D.b(b,-82,82,-DR-46,-DR-34,226,250); [D.c(b,(s*70,-DR-47,238),'+y',8.4,0,14,"cut") for s in(1,-1)]; D.b(b,-10,10,-DR-54,-DR-46,230,246); D.c(b,(-11,-DR-50,238),'+x',4.2,0,22,"cut"); D.b(b,-4,4,-DR-55,-DR-46,229,247,"cut"); D.b('HEATBAR',-50,50,-DR-34,-DR-28,232,246); D.metal.append('HEATBAR')
b='G10'; D.b(b,-82,82,-DR-88,-DR-80,222,254); [D.c(b,(s*70,-DR-89,238),'+y',8.1,0,10,"cut") for s in(1,-1)]; D.b(b,16,66 if 0 else 60,-DR-80,-DR-76,254 if 0 else 222,226) if 0 else None; D.b(b,-10.4+18,10.4+18,-DR-89,-DR-79,1,2,"cut") if 0 else None; [D.b(b,s*82,s*88,-DR-88,-DR-80,222,254) for s in(1,-1)]
D.b('SERVO',12,52,-DR-79.9,-DR-60,226,246); D.dark.append('SERVO'); 
# G11 roll holder for bags, at the back
for s,n in((1,'R'),(-1,'L')): b=f'G11_{n}'; D.b(b,s*104,s*110,96 if 0 else 100,124,60,180) if 0 else D.b(b,s*104,s*110,102,118,40,170); D.b(b,s*104,s*110,118,150,140,170); D.c(b,(s*103,142,158),'+x' if s>0 else '-x',10.4,0,9,"cut"); D.b(b,s*103,s*111,136.8,147.2,158,171,"cut"); [D.c(b,(s*103,110,z),'+x' if s>0 else '-x',5.4,0,9,"cut") for z in(60,120)]
D.c('ROLLROD',(-112,142,158),'+x',10,0,224); D.metal.append('ROLLROD'); D.c('ROLL',(-45,142,158),'+x',90,0,90); D.c('ROLL',(-46,142,158),'+x',25,0,92,"cut"); D.world('ROLL')
b='G12'; D.b(b,-60,60,40,98,40,43) if 0 else D.b(b,-60,60,30,100,20,23); D.b(b,-60,60,30,100,23,60); D.b(b,-57,57,33,97,23,61,"cut"); D.b(b,-20,20,29,34,30,45,"cut"); [D.c(b,(x,96,30),'+y',5.4,0,5,"cut") for x in(-40,40)]
for b,f,o in(('G01','G01_disc_plate','-Z'),('G02','G02_slotted_disc','-Z'),('G03','G03_guard_ring','-Z'),('G04','G04_hopper','+Z'),('G05','G05_wiper','+Z'),('G06','G06_light_gate_chute','+Z'),('G07','G07_bag_funnel','+Z'),('G13_R','G13_funnel_arm_x2','+Z'),('G08','G08_seal_anvil_holder','-Z'),('G09','G09_seal_bar_holder','+Z' if 0 else '-Z'),('G10','G10_seal_front_plate','-Y'),('G11_R','G11_roll_bracket_right','+X'),('G11_L','G11_roll_bracket_left','-X'),('G12','G12_electronics_box','-Z')): D.out(b,f,o)
po={'sealing bar closed':{'move':[[['G09','HEATBAR'],(0,46.5,0)]],'skip':['BAG']}}
D.finish(H,'counting_bagging_machine',second=['G13_R','G13_L','G01','G03','G08','G09','G10','G11_R','G11_L','G12'],poses=po,colors={"#dfe7ee":['BAG'],"#c9a227":['ROLL']})
