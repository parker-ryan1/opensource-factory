"""Screwdriving robot: three-axis machine that drives M3 screws into parts held on a moving table. The table moves along y, the head along x and z. Origin on the bench at the middle of the machine."""
import sys,os,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../common/cad']
from kit import *
D=Kit(); BX=240.; TZ=92.; HX=0.; HZ=0.
for s,n in((1,'R'),(-1,'L')):
    D.bar(f'BASE_{n}',s*BX,s*(BX+20),-270,270,14,54); D.bar(f'POST_{n}',s*BX,s*(BX+20),20,60,54,480)
    D.bar(f'BED_{n}',s*90,s*110,-250,250,34,54); D.rail(f'YRAIL_{n}',(s*100,-225,54),'y',450)
    for y,m in((-60,'F'),(60,'B')): D.block(f'YBLOCK_{m}{n}',(s*100,y,54),'y')
for y,n in((-270,'F'),(250,'B')): D.bar(f'CROSS_{n}',-BX,BX,y,y+20,34,54)
D.bar('BEAM',-BX,BX,20,60,400,420) if 0 else D.bar('BEAM',-BX,BX,20,40,380,420); D.rail('XRAIL',(-215,20,400),'x',430,'y',-1)
# table: ply or aluminium plate with a grid of holes for fixtures, on four printed risers V01
D.b('TABLE',-150,150,-120,120,TZ-6,TZ); [D.c('TABLE',(x,y,TZ-7),'+z',5.2,0,9,"cut") for x in range(-120,121,40) for y in range(-100,101,40)]; D.metal.append('TABLE')
for s,n in((1,'R'),(-1,'L')):
    for y,m in((-60,'F'),(60,'B')): b=f'V01_{m}{n}'; D.b(b,s*82,s*118,y-20,y+20,67,TZ-6); D.holes(b,(s*100,y,67),'+z',[(-10,-10),(10,-10),(-10,10),(10,10)],3.4,-1,20); D.holes(b,(s*100,y,71),'+z',[(-10,-10),(10,-10),(-10,10),(10,10)],6.6,0,16); D.c(b,(s*100,y,67),'+z',4.4,-1,20,"cut")
# table belt: motor at the back, idler at the front, clamp V02 under the table
b='V02'; D.b(b,-22,22,-16,16,TZ-12,TZ-6); D.b(b,-3,13,-16,16,60,TZ-12); D.b(b,7.2,8.9,-17,17,59,69,"cut"); D.holes(b,(0,0,TZ-12),'+z',[(-17,-10),(-17,10),(18,-10),(18,10)],4.4,-1,8)
b='V03'; D.b(b,-30,30,196,250,48,54); D.b(b,-30,30,244,250,34,54); D.nema_holes(b,(0,220,48),'+z',6); [D.c(b,(x,243,41),'+y',5.4,0,8,"cut") for x in(-24,24)]; D.nema('YMOTOR',(0,220,48),'+z',34,24); D.c('YPULLEY',(0,220,56),'+z',16,0,14); D.c('YPULLEY',(0,220,55),'+z',5,0,16,"cut"); D.metal.append('YPULLEY')
b='V04'; D.b(b,-20,20,-250,-215,48,54); D.b(b,-20,20,-250,-244,34,54); D.c(b,(0,-228,47),'+z',5.2,0,8,"cut"); [D.c(b,(x,-243,41),'-y',5.4,0,8,"cut") for x in(-14,14)]; D.c('YIDLER',(0,-228,56),'+z',16,0,12); D.c('YIDLER',(0,-228,54),'+z',8,0,2); D.c('YIDLER',(0,-228,46),'+z',5,0,24); D.metal.append('YIDLER')
# V05 gantry corner plates, V06 feet
for s,n in((1,'R'),(-1,'L')):
    for k,g in((0,1),(1,-1)):                                                    # above and below the beam
        b=f'V05_{n}{k}'; z=420 if k==0 else 380; D.b(b,s*(BX-46),s*BX,20,40,z,z+g*6); D.b(b,s*(BX-6),s*BX,20,40,z,z+g*46); D.vpoly(b,[(0,0),(30,0),(0,g*30)][::g],(s*(BX-6),30,z+g*6),(-s,0),5); D.c(b,(s*(BX-34 if 0 else BX-38),30,z-g),'+z' if g>0 else '-z',5.4,0,8,"cut"); D.c(b,(s*(BX-7),30,z+g*39),'+x' if s>0 else '-x',5.4,0,8,"cut")
    for y,m in((-255,'F'),(255,'B')): f=f'V06_{m}{n}'; D.c(f,(s*(BX+10),y,0),'+z',30,0,14); D.c(f,(s*(BX+10),y,-1),'+z',10,0,9,"cut"); D.c(f,(s*(BX+10),y,-1),'+z',5.4,0,16,"cut")
D.block('XBLOCK_A',(-24,20,400),'x','y',-1); D.block('XBLOCK_B',(24,20,400),'x','y',-1)
# V07 head plate: x blocks on its back, z rail on its front
b='V07'; D.b(b,-46,46,-1,7,300,440); [D.holes(b,(x,7,400),'-y',[(-10,-10),(10,-10),(-10,10),(10,10)],3.4,-1,9) for x in(-24,24)]; [D.c(b,(0,8,z),'-y',2.8,0,10,"cut") for z in(305,330,355,380,405,430)]
D.b(b,-46,46,-60,7,440,446); D.nema_holes(b,(0,-39 if 0 else -36,440),'+z',6) if 0 else None; D.nema('ZMOTOR',(-0,-36,446),'-z',40,0); D.nema_holes(b,(0,-36,440),'+z',6)
D.rail('ZRAIL',(0,-1,302),'z',136,'y',-1); D.block('ZBLOCK',(0,-1,345),'z','y',-1)
D.c('ZSCREW',(0,-36,446),'-z',8,40 if 0 else 1,140); D.metal.append('ZSCREW')
# V08 slide: nut and driver body. V09 clamps the driver; the driver floats 6 mm on two springs, so it presses the same however tall the screw is
b='V08'; D.b(b,-22,22,-22,-14,316,382); D.holes(b,(0,-14,345),'-y',[(-10,-10),(10,-10),(-10,10),(10,10)],3.4,-1,9); D.b(b,-22,22,-52,-22,372,382); D.c(b,(0,-36,371),'+z',10.4,0,12,"cut"); D.holes(b,(0,-36,371),'+z',[(5.66,5.66),(-5.66,5.66),(5.66,-5.66),(-5.66,-5.66)],3.2,0,12); D.b(b,-22,-14,-86,-14,316,324); D.b(b,14,22,-86,-14,316,324); D.b(b,-22,22,-94,-86 if 0 else -78,316,322); [D.c(b,(x,-86,315),'+z',4.2,0,9,"cut") for x in(-16,16)]
D.c('ZNUT',(0,-36,361.9),'+z',22,10,0) if 0 else D.c('ZNUT',(0,-36,368.5),'+z',22,0,3.5); D.c('ZNUT',(0,-36,372),'+z',10.2,0,10); D.c('ZNUT',(0,-36,368),'+z',8,-1,16,"cut"); D.metal.append('ZNUT')
b='V09'; D.b(b,-24,24,-128,-79,302,310); D.b(b,-24,24,-128,-96,264,310); D.c(b,(0,-112,263),'+z',25.3,0,48,"cut"); D.b(b,-1.5,1.5,-129,-120,263,311,"cut"); [D.c(b,(-25,-126 if 0 else -125.6,z),'+x',3.2,0,50,"cut") for z in(276,298)] if 0 else None; [D.c(b,(x,-86,301),'+z',4.2,0,10,"cut") for x in(-16,16)]; [D.b(b,s*10,s*24,-137,-128,264,310) for s in(1,-1)] if 0 else [D.b(b,s*1.5,s*9,-140,-124,264,310) for s in(1,-1)]; D.c(b,(0,-112,263),'+z',25.3,0,48,"cut"); [D.c(b,(-10,-134,z),'+x',3.4,0,20,"cut") for z in(276,298)]
D.c('DRIVERMOTOR',(0,-112,255),'+z',25,0,75); D.c('DRIVERMOTOR',(0,-112,222),'+z',4,0,33); D.dark.append('DRIVERMOTOR')
for x,n in((-16,'L'),(16,'R')): D.c(f'SPRINGPIN_{n}',(x,-86,296),'+z',4,0,36); D.c(f'SPRINGPIN_{n}',(x,-86,332),'+z',8,0,3); D.metal.append(f'SPRINGPIN_{n}')
D.c('BITHOLDER',(0,-112,205),'+z',11,0,36); D.c('BITHOLDER',(0,-112,221),'+z',4,0,21,"cut"); D.c('BIT',(0,-112,150),'+z',4,0,55); D.metal+=['BITHOLDER','BIT']
# V10 nozzle: holds a screw on the bit's tip with gentle suction
b='V10'; D.c(b,(0,-112,152),'+z',12,0,30); D.c(b,(0,-112,182),'+z',20,0,12); D.c(b,(0,-112,151),'+z',6.4,0,44,"cut"); D.b(b,8,20,-116,-108,184,192); D.c(b,(21,-112,188),'-x',3,0,20,"cut"); D.b(b,-20,-8,-115,-109,182,194); D.b(b,-24,-19,-116,-108,182,263.8) if 0 else None
b='V11'; D.b(b,-30,-26,-122,-102,176,300); D.b(b,-26,-24,-122,-102,264,300); D.b(b,-26,-20.1,-122,-102,176,182) if 0 else None; D.b(b,-30,-20.1,-120,-104,180,196) if 0 else D.b(b,-30,-20,-120,-104,184,192) if 0 else None; D.c(b,(-31,-112,188),'+x',3.4,0,6,"cut"); D.c(b,(-31,-112,272),'+x',3.4,0,8,"cut"); D.c(b,(-31,-112,292),'+x',3.4,0,8,"cut"); D.b(b,-26,-20,-116,-108,184,192)
# x motor and idler on the gantry
b='V12'; D.b(b,-300,-254 if 0 else -260,14,20,376,424); D.b(b,-306,-260,14,70,370,376) if 0 else None
D.b(b,-304,-260,14,20,378,422); D.b(b,-260,-242,14,20,378,398); [D.c(b,(-251,13,z),'+y',5.4,0,8,"cut") for z in(388,)]; D.nema_holes(b,(-282,14,400),'+y',6); D.nema('XMOTOR',(-282,20,400),'-y',34,24); D.c('XPULLEY',(-282,12,400),'-y',16,0,14); D.c('XPULLEY',(-282,13,400),'-y',5,0,16,"cut"); D.metal.append('XPULLEY')
b='V13'; D.b(b,242,290,14,20,385,415); D.c(b,(276,13,400),'+y',5.2,0,8,"cut"); [D.c(b,(251,13,z),'+y',5.4,0,8,"cut") for z in(392,408)]; D.c('XIDLER',(276,12,400),'-y',16,0,12); D.c('XIDLER',(276,14,400),'-y',8,0,2); D.c('XIDLER',(276,22,400),'-y',5,0,26); D.metal.append('XIDLER')
b='V14'; D.b(b,-30,30,7,12,416,436); D.b(b,-20,20,7,12.9,404,416) if 0 else None; [D.c(b,(x,6,430),'+y',3.4,0,8,"cut") for x in(-24,24)]
# V15 screw rack: bolts to the table and holds 72 screws by their heads, 10 mm apart. The table and head can reach every one
b='V15'; D.b(b,81,147,-116,2,TZ,124); D.b(b,85,143,-112,-2,TZ-1,TZ+8,"cut") if 0 else None
for x,y in((120,-100),(120,-20)): D.c(b,(x,y,TZ-1),'+z',5.4,0,40,"cut"); D.c(b,(x,y,TZ+6),'+z',10,0,40,"cut")
RACK=[(x,y) for x in range(89,144,9) for y in range(-109,1,9) if min(math.hypot(x-120,y+100),math.hypot(x-120,y+20))>8.5]; print(len(RACK),'screw places')
for x,y in RACK: D.c(b,(x,y,TZ+4),'+z',3.6,0,40,"cut")
b='V16'; D.b(b,-235,-125 if 0 else -130,190,249.9,54,58) if 0 else D.b(b,-238,-125,150,262,54,58); D.b(b,-238,-233,150,262,58,64); [D.c(b,(x,260,53),'+z',5.4,0,6,"cut") for x in(-225,-140)]; [D.c(b,(x,y,53),'+z',3.4,0,6,"cut") for x in(-215,-165) for y in(170,225)]
D.b('PUMP',-222,-160,165,230,58,96); D.c('PUMP',(-191,197,96),'+z',27,0,30); D.b('VALVE',-150,-130,180,215,58,84); D.dark+=['PUMP','VALVE']
# a part being screwed together
D.b('PART',-50,50,-105,-5,TZ,TZ+30); D.world('PART')
for b,f,o in(('V01_FR','V01_table_riser_x4','-Z'),('V02','V02_table_belt_clamp','+Z'),('V03','V03_table_motor_bracket','+Z'),('V04','V04_table_idler_bracket','+Z'),('V05_R0','V05_gantry_bracket_x4','-Z'),('V06_FR','V06_foot_x4','+Z'),('V07','V07_head_plate','+Y'),('V08','V08_z_slide','+Y'),('V09','V09_driver_clamp','+Z'),('V10','V10_screw_nozzle','+Z'),('V11','V11_nozzle_arm','-X'),('V12','V12_x_motor_bracket','-Y'),('V13','V13_x_idler_bracket','-Y'),('V14','V14_x_belt_clamp','-Y'),('V16','V16_pump_plate','-Z'),('V15','V15_screw_rack','-Z')): D.out(b,f,o)
Z=['ZBLOCK','V08','ZNUT','V09','DRIVERMOTOR','SPRINGPIN_L','SPRINGPIN_R','BITHOLDER','BIT','V10','V11']; X=Z+['XBLOCK_A','XBLOCK_B','V07','V14','ZMOTOR','ZRAIL','ZSCREW']; Y=['TABLE','V02','PART','V15']+[f'V01_{a}{b}' for a in 'FB' for b in 'LR']+[f'YBLOCK_{a}{b}' for a in 'FB' for b in 'LR']
po={'head up':{'move':[[Z,(0,0,20)]]},'head down':{'move':[[Z,(0,0,-26)]]},'head left':{'move':[[X,(-150,0,0)]]},'head picking a screw':{'move':[[X,(116,0,0)],[Z,(0,0,-24.5)]],'skip':['V15']},'head right':{'move':[[X,(150,0,0)]]},'table front':{'move':[[Y,(0,-120,0)]]},'table back':{'move':[[Y,(0,95,0)]]}}
D.finish(H,'screwdriving_robot',second=['V01_FR','V01_FL','V01_BR','V01_BL','V03','V04','V05_L0','V05_R0','V05_L1','V05_R1','V06_FR','V06_FL','V06_BR','V06_BL','V12','V13'],poses=po,colors={"#2f5f9e":['PART']})
