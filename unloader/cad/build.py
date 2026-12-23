"""Print farm unloader: a lift in front of a stack of 3D printers. A jaw grips the front tab of a flexible print sheet, peels it up and pulls it onto a tray, parks it in a rack, then slides a clean sheet in.
x runs from the printers (negative) to the machine, z up."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../common/cad']
from kit import *
D=Kit(); T=640.; SH=257.                                   # tray top as drawn; print sheet size
HI=1700.; PY=205.; PX=150.                                 # posts
for s,n in((1,'L'),(-1,'R')):
    D.bar(f'POST_{n}',PX-20,PX+20,s*PY,s*(PY+20),20,HI); D.bar(f'FOOT_{n}',-40,420,s*PY,s*(PY+20),0,20); D.rail(f'ZRAIL_{n}',(PX,s*PY,90),'z',1540,'y',-s); D.block(f'ZBLOCK_{n}',(PX,s*PY,T-60),'z','y',-s)
    # U01 side plate joins the tray frame to the lift rail and clamps the lift belt
    b=f'U01_{n}'; D.b(b,PX-40,PX+40,s*184,s*192,T-90,T-22); [D.c(b,(PX+u,s*184,T-60+v),'+y' if s>0 else '-y',3.4,-1,9,"cut") for u in(-10,10) for v in(-10,10)]; [D.c(b,(PX+u,s*184,T-32),'+y' if s>0 else '-y',5.4,-1,9,"cut") for u in(-30,30)]
    D.b(b,PX+26,PX+40,s*192,s*200,T-90,T-60); D.b(b,PX+32.2,PX+33.9,s*193,s*201,T-91,T-59,"cut")
    D.bar(f'FRAME_{n}',0,360,s*164,s*184,T-42,T-22); D.rail(f'XRAIL_{n}',(5,s*174,T-22),'x',350); D.block(f'XBLOCK_{n}',(330,s*174,T-22),'x')
    # belts: one loop each side, both turned by the shaft across the top
    b=f'U02_{n}'; D.b(b,PX+20,PX+66,s*(PY-7),s*(PY+20),HI-40,HI-32); D.b(b,PX+20,PX+26,s*(PY-7),s*(PY+20),HI-60,HI); D.b(b,PX+26,PX+66,s*(PY+12),s*(PY+20),HI-40,HI); D.c(b,(PX+46,s*(PY+11),HI-16),'+y' if s>0 else '-y',22.1,-1,7,"cut"); D.c(b,(PX+46,s*(PY+11),HI-16),'+y' if s>0 else '-y',12,0,12,"cut"); D.c(b,(PX+19,s*(PY+6),HI-51),'+x',5.4,0,8,"cut"); D.c(b,(PX+19,s*(PY+6),HI-9),'+x',5.4,0,8,"cut")
    D.c(f'PULLEY_{n}',(PX+46,s*(PY-6),HI-16),'+y' if s>0 else '-y',16,0,14); D.c(f'PULLEY_{n}',(PX+46,s*(PY-6),HI-16),'+y' if s>0 else '-y',8,-1,15,"cut"); D.metal.append(f'PULLEY_{n}')
    b=f'U03_{n}'; D.b(b,PX+20,PX+66,s*(PY+12),s*(PY+20),40,84); D.b(b,PX+20,PX+26,s*(PY-7),s*(PY+20),40,84); D.c(b,(PX+46,s*(PY+11),62),'+y' if s>0 else '-y',5.2,-1,10,"cut"); D.b(b,PX+41,PX+51,s*(PY+11),s*(PY+21),59.4,64.6,"cut"); D.c(b,(PX+19,s*(PY+4),50),'+x',5.4,0,8,"cut"); D.c(b,(PX+19,s*(PY+4),75),'+x',5.4,0,8,"cut")
    D.c(f'IDLER_{n}',(PX+46,s*(PY-6),62),'+y' if s>0 else '-y',16,0,14); D.c(f'IDLER_{n}',(PX+46,s*(PY-6),62),'+y' if s>0 else '-y',5,-1,28); D.metal.append(f'IDLER_{n}')
D.c('SHAFT',(PX+46,-(PY+19),HI-16),'+y',8,0,2*PY+38); D.metal.append('SHAFT'); [D.c(f'U02_{n}',(PX+46,s*(PY+11),HI-16),'+y' if s>0 else '-y',8.6,0,12,"cut") for s,n in((1,'L'),(-1,'R'))]
D.bar('TOPBAR',PX-20,PX+20,-PY,PY,HI-20,HI); D.bar('BOTBAR',PX-20,PX+20,-PY,PY,20,40); D.bar('BACKBAR',400,420,-PY,PY,0,20)
# U04 worm gear motor mount in the middle of the top bar; the worm holds the tray up when the power is off
b='U04'; D.b(b,PX+20,PX+26,-40,40,HI-60,HI+0); D.b(b,PX+26,PX+90,-40,-34,HI-60,HI); [D.c(b,(PX+19,y,z),'+x',5.4,0,8,"cut") for y in(-22,28) for z in(HI-10,)]; D.c(b,(PX+46,-41,HI-16),'+y',14,0,8,"cut"); [D.c(b,(PX+46+u,-41,HI-32+v),'+y',4.4,0,8,"cut") for u in(-14,14) for v in(-20,8)]
D.b('WORMBOX',PX+28,PX+72,-34,2,HI-56,HI-0); D.c('WORMBOX',(PX+46,-35,HI-16),'+y',8.05,0,40,"cut"); D.b('WORMBOX',PX+72,PX+130,-30,-2,HI-54,HI-26); D.dark.append('WORMBOX')
# tray and its frame
D.bar('FRAME_F',2,22,-164,164,T-42,T-22); D.bar('FRAME_B',330,350,-164,164,T-42,T-22); D.b('TRAY',2,268,-134,134,T-5,T); D.metal.append('TRAY')
for i,(x,y) in enumerate(((12,-100),(12,100))): b=f'U05_{i}'; D.b(b,x-10,x+10,y-20,y+20,T-22,T-5); D.c(b,(x,y-12,T-22),'+z',5.4,-1,18,"cut"); D.c(b,(x,y+12,T-22),'+z',3.4,-1,18,"cut")
for i,y in enumerate((-100,100)): b=f'U06_{i}'; D.b(b,240,350,y-15,y+15,T-22,T-14); D.b(b,240,262,y-15,y+15,T-22,T-5); D.c(b,(251,y,T-22),'+z',3.4,-1,18,"cut"); D.c(b,(340,y,T-22),'+z',5.4,-1,9,"cut")
# jaw bridge: slides the length of the tray. Its arms reach over the tray, so the jaw can go past the tray's front edge
D.bar('BRIDGE',320,340,-187.5,187.5,T+3,T+23)
for s,n in((1,'L'),(-1,'R')): b=f'U07_{n}'; D.b(b,313,347,s*160.5,s*187.5,T-9,T+3); [D.c(b,(330+u,s*174+v,T-9),'+z',3.4,-1,13,"cut") for u in(-10,10) for v in(-10,10)]; D.b(b,313,320,s*160.5,s*187.5,T+3,T+20); D.c(b,(312,s*174,T+13),'+x',5.4,0,9,"cut")
JX=245.                                                     # jaw tip as drawn: just behind the tray's middle, holding a sheet's tab
b='U08'; D.b(b,312,320,-60,60,T+3,T+33); D.b(b,302,320,-60,60,T+1.2,T+6.2); D.poly(b,[(JX,-28),(JX+4,-32),(314,-32),(314,32),(JX+4,32),(JX,28)],T+1.2,5); [D.c(b,(311,y,T+13),'+x',5.4,0,10,"cut") for y in(-50,50)]; [D.b(b,298,319,y-3,y+3,T+6,T+30) for y in(-38,38)]; [D.c(b,(306,y-4,T+23),'+y',3.2,0,8,"cut") for y in(-38,38)]
b='U09'; D.b(b,JX,310,-30,30,T+7.2,T+13); D.b(b,298,312,-34.5,34.5,T+17,T+29); D.b(b,298,310,-30,30,T+7.2,T+29); D.c(b,(306,-35,T+23),'+y',3.2,0,70,"cut"); [D.b(b,JX+2+4*i,JX+3+4*i,-29,29,T+6.6,T+8,"cut") for i in range(4)]
D.b('U09',298,304,-4,4,T+29,T+52); D.c('U09',(297,0,T+48),'+x',1,0,1,"cut") if 0 else D.c('U09',(301,-5,T+48),'+y',3.2,0,10,"cut"); D.b('HORN',345,349,-2.5,18,T+43,T+46) if 0 else D.c('HORN',(361,0,T+41),'+z',8,0,4); D.b('HORN',357,365,-19,0,T+42.5,T+45); D.b('LINK',300,364,-8.5,-4.2,T+46,T+50) if 0 else D.c('LINK',(301,-7,T+48),'+x',3,0,60); D.c('LINK',(301,-8.5,T+48),'+y',3,0,13); D.c('LINK',(361,-15,T+45),'+z',3,0,4.5); D.b('LINK',359.5,362.5,-16.5,-5.5,T+46.5,T+49.5); D.metal+=['HORN','LINK']; D.c('JAWPIN',(306,-42,T+23),'+y',3,0,84); D.metal.append('JAWPIN'); D.b('SERVO',341,381,-10,10,T+3,T+41); D.dark.append('SERVO'); b='U10'; D.b(b,340,385,10,14,T+3,T+41); D.b(b,340,385,-14,-10,T+3,T+41); D.b(b,340,344,-24,-14,T+3,T+23); D.b(b,340,344,14,24,T+3,T+23); [D.c(b,(339,y,T+13),'+x',5.4,0,6,"cut") for y in(-19,19)]
# belt motor for the jaw
b='U11'; D.b(b,350,406,124,163,T-28,T-22); D.b(b,361,406,124,172,T-28,T-22); D.b(b,350,356,124,163,T-42,T-22); [D.c(b,(349,y,T-34),'+x',5.4,0,8,"cut") for y in(131,155)]; D.nema_holes(b,(383,148,T-28),'+z',6); D.nema('JAWMOTOR',(383,148,T-28),'+z',34,21)
D.c('JAWPULLEY',(383,148,T-20),'+z',16,0,12); D.c('JAWPULLEY',(383,148,T-21),'+z',5,0,14,"cut"); D.c('JAWIDLER',(12,148,T-20),'+z',16,0,12); D.c('JAWIDLER',(12,148,T-21),'+z',5,0,16); D.c('JAWIDLER',(12,148,T-22),'+z',8,0,2); D.metal+=['JAWPULLEY','JAWIDLER']      # the belt runs between them under the tray's edge
b='U07_L'; D.b(b,330,347,151,160.4,T-20,T-9); D.b(b,330,347,151,170,T-9,T+3); D.b(b,329,348,155.2,156.9,T-21,T-10.5,"cut")
# printers, drawn as simple open boxes, and the sheet rack under them
W=[]
def world(b,*a): D.b(b,*a); W.append(b); D.world(b)
for i,z in enumerate((560,1110)):
    world(f'PRINTER_{i}',-430,-40,-195,195,z,z+440); D.b(f'PRINTER_{i}',-400,-39,-165,165,z+50,z+400,"cut"); world(f'BED_{i}',-320,-62,-129,129,z+62,z+78); 
    if i: world(f'SHEET_{i}',-320,-45,-128.5,128.5,z+78,z+79)
D.b('SHEET_T',10,267,-128.5,128.5,T,T+1); W.append('SHEET_T'); D.world('SHEET_T'); D.c('PRINT',(120,-20,T+1),'+z',90,0,70); W.append('PRINT'); D.world('PRINT')
for s,n in((1,'L'),(-1,'R')):
    for x,m in((-430,'B'),(-60,'F')): D.bar(f'STAND_{m}{n}',x,x+20,s*195,s*215,0,1560)
    for i,z in enumerate((540,1090)): D.bar(f'SIDE_{i}{n}',-410,-60,s*195,s*215,z,z+20)
for i,z in enumerate((540,1090)): D.bar(f'CROSSB_{i}',-430,-410,-195,195,z,z+20); D.bar(f'CROSSF_{i}',-60,-40,-195,195,z,z+20)
# U12 slotted combs hold four clean sheets close together and two finished ones with room for prints
SL=[173,188,203,218,238,408]
for s,n in((1,'L'),(-1,'R')):
    for x,m in((-310,'B'),(-85,'F')):
        for part,(z0,z1) in enumerate(((148,353),(383,423))):
            b=f'U12_{m}{n}{part}'; D.b(b,x,x+25,s*189,s*195,z0,z1); D.b(b,x,x+25,s*135,s*189,z0,z0+5) if 0 else None
            for z in SL:
                if z0<z<z1: D.b(b,x,x+25,s*116,s*190,z-4,z-.5)
            [D.c(b,(x+12.5,s*188,z),'+y' if s>0 else '-y',5.4,0,9,"cut") for z in((155,343) if part==0 else (388,415))]
        D.bar(f'RACKBAR_{m}{n}',x,x+25,s*195,s*195.0+s*0.1,0,1) if 0 else None
    for i,z in enumerate((145,333,381)): D.bar(f'RACK_{i}{n}',-410,-60,s*195,s*215,z,z+20)
for k,z in enumerate(SL): D.b(f'STORED_{k}',-302,-45,-128.5,128.5,z,z+1); W.append(f'STORED_{k}'); D.world(f'STORED_{k}')
D.out('U01_L','U01_side_plate_left','-Y'); D.out('U01_R','U01_side_plate_right','+Y')
for n,m in(('L','left'),('R','right')): D.out(f'U02_{n}',f'U02_top_bearing_{m}','-X'); D.out(f'U03_{n}',f'U03_belt_tensioner_{m}','-X'); D.out(f'U07_{n}',f'U07_bridge_foot_{m}','-X')
for b,f,o in(('U04','U04_worm_motor_mount','-X'),('U05_0','U05_tray_front_spacer_x2','-Z'),('U06_0','U06_tray_back_spacer_x2','-Z'),('U08','U08_lower_jaw','+X'),('U09','U09_upper_jaw','-Z'),('U10','U10_servo_bracket','-Z' if 0 else '-X'),('U11','U11_jaw_motor_bracket','+X' if 0 else '+X'),('U12_FL0','U12_sheet_comb_x4','+X'),('U12_FL1','U12_single_comb_x4','+X')): D.out(b,f,o)
JAW=['HORN','LINK','BRIDGE','U07_L','U07_R','U08','U09','JAWPIN','SERVO','U10','XBLOCK_L','XBLOCK_R']; Z=JAW+['U01_L','U01_R','ZBLOCK_L','ZBLOCK_R','FRAME_L','FRAME_R','FRAME_F','FRAME_B','XRAIL_L','XRAIL_R','TRAY','U05_0','U05_1','U06_0','U06_1','U11','JAWMOTOR','JAWPULLEY','JAWIDLER']
po={'jaw on the lowest sheet':{'move':[[Z,(0,0,166.5-T)],[JAW,(-305,0,0)]],'skip':['SHEET_T','PRINT','STORED_0']},'jaw on the top printer':{'move':[[Z,(0,0,1181.5-T)],[JAW,(-305,0,0)]],'skip':['SHEET_T','PRINT','SHEET_1']},'jaw at the front':{'move':[[JAW,(-305,0,0)]],'skip':['SHEET_T','PRINT']},'tray at the lowest sheet':{'move':[[Z+['SHEET_T'],(0,0,166.5-T)]],'skip':['PRINT']},'tray at the top printer':{'move':[[Z+['SHEET_T','PRINT'],(0,0,1188-T)]],'skip':[]}}
D.finish(H,'print_farm_unloader',second=['U02_L','U02_R','U03_L','U03_R','U04','U11']+[b for b in D.seen if b[:3]=='U12'],poses=po,colors={"#d6dade":[b for b in W if b[:4]=='PRIN' and b!='PRINT']+['BED_0','BED_1'],"#c9a227":[b for b in W if b[:2] in('SH','ST')],"#2f5f9e":['PRINT']})
