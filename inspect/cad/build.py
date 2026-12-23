"""Inspection station: weighs a part, photographs it from above and from the side against a lit background, then sweeps it into the good or the reject bin."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../common/cad']
from kit import *
D=Kit(); PZ=96.                                             # top of the weighing platform
for s,n in((1,'R'),(-1,'L')): D.bar(f'BASE_{n}',s*140,s*160,-150,190,10,30)
for y,n in((-150,'F'),(-10,'M'),(170,'B')): D.bar(f'CROSS_{n}',-140,140,y,y+20,10,30)
D.bar('MAST',-10,10,190,210,10,470); D.bar('ARM',-10,10,20,190,450,470)
for s in(1,-1):
    for y,m in((-140,'F'),(180,'B')): b=f"I01_{m}{'R' if s>0 else 'L'}"; D.c(b,(s*150,y,0),'+z',26,0,10); D.c(b,(s*150,y,-1),'+z',10,0,6,"cut"); D.c(b,(s*150,y,-1),'+z',5.4,0,12,"cut")
# I02 load cell foot, bolted to the middle cross bar; the bar load cell carries the platform on its free end
b='I02'; D.b(b,-60,-14,-12,12,30,40); D.b(b,-60,-14,-12,12,30,36); D.holes(b,(0,0,29),'+z',[(-50,0),(-24,0)],5.4,0,12)
D.b('LOADCELL',-60,20,-6.35,6.35,40,52.7); D.holes('LOADCELL',(0,0,39),'+z',[(-55,0),(-40,0),(0,0),(15,0)],4.2,0,15); D.metal.append('LOADCELL')
b='I14'; D.b(b,-8,20,-12,12,52.7,62); D.holes(b,(0,0,52),'+z',[(0,0),(15,0)],4.4,0,15)
b='I03'; D.b(b,-62,62,-62,62,62,66); D.b(b,-62,62,-62,62,66,92); D.b(b,-58,58,-58,58,66,93,"cut"); D.holes(b,(0,0,52),'+z',[(0,0),(15,0)],4.4,0,15); D.b(b,-63,-57,-6,6,68,76,"cut")
D.b('LIGHTPANEL',-55,55,-55,55,66,70); b='I04'; D.b(b,-62,62,-62,62,92,PZ); D.b(b,-57.6,57.6,-57.6,57.6,88,92); D.b(b,-54,54,-54,54,87,PZ-1.6,"cut")       # white cover: thin over the light so it glows evenly
# I05 top camera and ring light on a slide clamp, so height can be set
b='I05'; D.b(b,-22,22,16 if 0 else 12,20,430,470); D.b(b,-22,-10.2,20,60,430,470); D.b(b,10.2,22,20,60,430,470); [D.c(b,(-23,y,460),'+x',5.4,0,46,"cut") for y in(30,50)]; D.b(b,-22,22,-22,12,430,436); D.c(b,(0,0,429),'+z',17,0,8,"cut"); D.holes(b,(0,0,429),'+z',[(-14,-14),(14,-14),(-14,-0) if 0 else (-14,10),(14,10)],2.6,0,8)
D.b('CAMERA_TOP',-19,19,-19,11.5,436.1,438); D.c('CAMERA_TOP',(0,0,436.1),'-z',14,0,20); D.dark.append('CAMERA_TOP')
b='I06'; D.c(b,(0,0,392),'+z',100,0,14); D.c(b,(0,0,391),'+z',94,0,11,"cut"); D.c(b,(0,0,391),'+z',44,0,20,"cut"); D.holes(b,(0,0,401),'+z',[(38,0),(-38,0)],3.4,0,6)
for t,n in((1,'R'),(-1,'L')): b=f'I15_{n}'; D.b(b,t*30,t*44,-8,8,406,410); D.b(b,t*30,t*34,-8,8,406,430); D.b(b,t*15,t*34,-8,8,426,430); D.c(b,(t*38,0,405),'+z',2.8,0,6,"cut"); D.c(b,(t*19.5,0,425),'+z',2.6,0,6,"cut")
D.c('RINGLIGHT',(0,0,396),'+z',92,0,6); D.c('RINGLIGHT',(0,0,395),'+z',50,0,8,"cut"); [D.c('I05',(s*19.5,0,429),'+z',3.2,0,8,"cut") for s in(1,-1)]
# I07 side camera on its own post, I08 plain backdrop opposite
D.bar('SIDEPOST',-150,-130 if 0 else -140+0,0,0.1,0,1) if 0 else D.bar('SIDEPOST',-10,10,-170,-150,10,150)
b='I07'; D.b(b,-22,22,-150,-144,96,150); D.b(b,-22,-18,-144,-124,100,146); D.b(b,18,22,-144,-124,100,146); D.b(b,-18,18,-144,-124,100,104); [D.c(b,(0,-143,z),'-y',5.4,0,8,"cut") for z in(112,140)]; D.b('CAMERA_SIDE',-17.5,17.5,-128,-126,106,140); D.c('CAMERA_SIDE',(0,-126,123),'+y',14,0,16); D.dark.append('CAMERA_SIDE')
b='I08'; D.b(b,-45,45,86,89,100,195); D.b(b,-45,45,89,107,100,104); [D.b(b,x-2,x+2,89,107,100,140) for x in(-40,40)]; [D.c(b,(x,98,99),'+z',4.4,0,6,"cut") for x in(-25,25)]
b='I09'; D.b(b,-50,50,90,170 if 0 else 107,94,100); D.b(b,-50,-40,92,107,30,94) if 0 else None; [D.b(b,x-8,x+8,101,107,30,94) for x in(-40,40)]; [D.b(b,x-8,x+8,107,190,30,36) for x in(-40,40)]; [D.vpoly(b,[(0,0),(30,0),(0,40)],(x,107,36),(0,1),6) for x in(-40,40)]; [D.c(b,(x,180,29),'+z',5.4,0,8,"cut") for x in(-40,40)]; [D.c(b,(x,98,93),'+z',4.4,0,8,"cut") for x in(-25,25)]
# sweeper: a servo swings a soft arm over the platform, left for reject and right for good
b='I10'; D.b(b,-16,16,120 if 0 else 112,170,218 if 0 else 236,240); D.b(b,-16,16,170,190,200,240); D.b(b,-10.2,10.2,1700,1701,0,1,"cut") if 0 else None; D.b(b,-10.6,10.6,118,158.5,235,241,"cut"); [D.c(b,(0,191,z),'-y',5.4,0,22,"cut") for z in(208,228)]; D.holes(b,(0,0,235),'+z',[(-5,114.5),(5,114.5),(-5,162.5),(5,162.5)],3.4,0,6)
D.b('SERVO',-10,10,118.5,158,214,254 if 0 else 250); D.b('SERVO',-10,10,111 if 0 else 112,165,240.1,242.6); D.c('SERVO',(0,128.5,214),'-z',6,0,9); D.dark.append('SERVO')
# I16 hub carries two I11 arms, 90 degrees apart, with the part between them: swing either way to push it into either bin
Y=128.5; b='I16'; D.c(b,(0,Y,204),'+z',60,0,6); D.c(b,(0,Y,203),'+z',6.2,0,8,"cut")
for g,n in((-45,'R'),(-135,'L')):
    b=f'I11_{n}'; q=lambda b,r0,r1,w0,w1,z,h,k="join":D.poly(b,[(r0,w0),(r1,w0),(r1,w1),(r0,w1)],z,h,k,(0,Y),g)
    q(b,13,183,-5,5,198,6); q(b,68,183,1,5,PZ+4,16); q(b,68,78,1,5,116,82); q(b,173,183,1,5,116,82)
    for r in(17,25): x,y=r*cos(radians(g)),Y+r*sin(radians(g)); D.c(b,(x,y,197),'+z',3.2,0,8,"cut"); D.c('I16',(x,y,203),'+z',3.4,0,8,"cut")
for s,n in((1,'R'),(-1,'L')):
    b=f'I12_{n}'; D.vpoly(b,[(66,88),(130,58),(166,58),(166,54),(130,54),(66,84)],(0,0,0),(s,0),124); [D.vpoly(b,[(66,84),(66,96),(130,74),(166,76),(166,54),(130,54)],(0,y,0),(s,0),3) for y in(-60.5,60.5)]; D.b(b,s*142,s*158,-62,62,30,56); [D.c(b,(s*150,y,29),'+z',5,0,20,"cut") for y in(-50,50)]
    b=f'BIN_{n}'; D.b(b,s*172,s*292,-52,52,0,50); D.b(b,s*174.4,s*289.6,-49.6,49.6,2.4,51,"cut"); D.world(b)
D.c('PART',(0,0,PZ),'+z',44,0,14); D.c('PART',(0,0,PZ-1),'+z',10,0,16,"cut"); D.world('PART')
b='I13'; D.b(b,52,134,110,168,30,60); D.b(b,54.5,131.5,112.5,165.5,33,61,"cut"); [D.b(b,x0,x0+16,168,190,30,34) for x0 in(56,112)]; [D.c(b,(x,180,29),'+z',5.4,0,6,"cut") for x in(64,120)]; D.b(b,51,55,130,150,40,52,"cut")
for b,f,o in(('I01_FR','I01_foot_x4','+Z'),('I02','I02_load_cell_foot','-Z'),('I03','I03_platform_box','-Z'),('I04','I04_glowing_cover','+Z'),('I14','I14_load_cell_spacer','-Z'),('I15_R','I15_ring_light_hanger_x2','-Y'),('I05','I05_top_camera_mount','+Y' if 0 else '-Z'),('I06','I06_ring_light_holder','+Z'),('I07','I07_side_camera_mount','-Y'),('I08','I08_backdrop','-Y'),('I09','I09_backdrop_stand','+Z'),('I10','I10_servo_bracket','+Z'),('I11_R','I11_sweeper_arm_x2','NE'),('I16','I16_sweeper_hub','-Z'),('I12_R','I12_chute_right','+Y'),('I12_L','I12_chute_left','+Y'),('I13','I13_electronics_tray','-Z')): D.out(b,f,o)
D.finish(H,'inspection_station',second=[f'I01_{a}{b}' for a in 'FB' for b in 'LR']+['I02','I14','I15_R','I15_L','I07','I05','I06','I10','I13','I08','I09'],colors={"#f4f2ea":['I04','LIGHTPANEL','RINGLIGHT'],"#2f5f9e":['BIN_R','BIN_L'],"#c9a227":['PART']})
