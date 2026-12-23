"""Box packing cell: a plunger pushes a flat, creased cardboard blank down through a forming frame so its walls fold up; a slide moves the box under the filling point, folding ploughs close the lid, then rollers press on the tape and label.
x is the way boxes travel: 0 forming, 260 filling, 520 and beyond closing and labelling."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../../common/cad']
from kit import *
D=Kit(); L,W,HB=160.,120.,60.; TZ=120.; FZ=TZ+HB+14.          # box outside; slide table top; underside of the forming frame
X1=960.
for s,n in((1,'L'),(-1,'R')):
    D.bar(f'BED_{n}',-160,X1,s*130,s*150,80,100); D.bar(f'BASE_{n}',-160,X1,s*130,s*150,0,20)
    for x,m in((-160,'A'),(140,'B'),(440,'C'),(740,'D'),(940,'E')): D.bar(f'LEG_{m}{n}',x,x+20,s*130,s*150,20,80)
    for x,m in((-160,'A'),(140,'B')): D.bar(f'TOWER_{m}{n}',x,x+20,s*130,s*150,100,520)
    D.bar(f'DIEBAR_{n}',-140,140,s*130,s*150,FZ+10,FZ+30); D.bar(f'HEAD_{n}',-140,140,s*130,s*150,500,520)
    D.b(f'TABLE_{n}',-150,X1-10,s*12,s*130,TZ-6,TZ); D.metal.append(f'TABLE_{n}')
for x,m in((-160,'A'),(140,'B'),(440,'C'),(740,'D'),(940,'E')): D.bar(f'TIE_{m}',x,x+20,-130,130,0,20); [D.bar(f'HALF_{m}{n}',x,x+20,s*14,s*130,80,100) for s,n in((1,'L'),(-1,'R'))]; [(D.b(f'P12_{m}{n}',x-2,x+22,s*16,s*56,100,TZ-6),[D.c(f'P12_{m}{n}',(x+10,s*v,99),'+z',d,0,16,"cut") for v,d in((26,4.4),(46,5.4))]) for s,n in((1,'L'),(-1,'R'))]
[D.bar(f'HEADTIE_{n}',x,x+20,-130,130,500,520) for x,n in((-46,'A'),(26,'B'))]
for x in(-120,60,300,560,680,820):
    for s,n in((1,'L'),(-1,'R')): b=f'P01_{x}{n}'; D.b(b,x-12,x+12,s*106,s*128,100,TZ-6) if 0 else D.b(b,x-12,x+12,s*108,s*150,100,TZ-6); D.b(b,x-13,x+13,s*130.2,s*151,106,TZ-5,"cut"); D.c(b,(x,s*119,99),'+z',4.4,0,16,"cut"); D.c(b,(x,s*140,99),'+z',5.4,0,8,"cut")
# P02 forming corners: rounded lips fold the walls up as the plunger pushes the blank through
for a,m in((-1,'A'),(1,'B')):
    for s,n in((1,'L'),(-1,'R')):
        b=f'P02_{m}{n}'; x0,y0=L/2+1,W/2+1
        D.b(b,a*x0,a*(x0+30),s*(y0-40),s*(y0+88),FZ,FZ+10); D.b(b,a*(x0-40),a*(x0+30),s*y0,s*(y0+88),FZ,FZ+10); D.b(b,a*x0,a*(x0+8),s*(y0-40),s*(y0+8),FZ,FZ+22); D.b(b,a*(x0-40),a*(x0+8),s*y0,s*(y0+8),FZ,FZ+22)
        D.c(b,(a*(x0+8),s*(y0-40),FZ+22),'+y' if s>0 else '-y',16,0,48); D.c(b,(a*(x0-40),s*(y0+8),FZ+22),'+x' if a>0 else '-x',16,0,48)
        D.b(b,a*(x0-41),a*x0,s*(y0-41),s*y0,FZ-11,FZ+32,"cut"); [D.c(b,(a*u,s*140,FZ-1),'+z',5.4,0,12,"cut") for u in(x0-30,x0+20)]
# P03 plunger on a screw with two guide rods
b='P03'; D.b(b,-L/2+3,L/2-3,-W/2+3,W/2-3,330,336); D.b(b,-40,40,-9,9,336,350); D.b(b,-9,9,-50,50,336,350); D.c(b,(0,0,336),'+z',34,0,20); D.c(b,(0,0,329),'+z',9,0,30,"cut"); D.c(b,(0,0,353),'+z',10.3,0,4,"cut"); D.holes(b,(0,0,344),'+z',[(8,0),(-8,0),(0,8),(0,-8)],2.8,0,13)
for y,n in((-42,'R'),(42,'L')): D.c(b,(0,y,336),'+z',18,0,24); D.c(b,(0,y,340),'+z',8.1,0,21,"cut"); D.c(f'ROD_{n}',(0,y,340),'+z',8,0,270); D.metal.append(f'ROD_{n}')
D.c('NUT',(0,0,356),'+z',22,0,3.5); D.c('NUT',(0,0,353.1),'+z',10.2,0,3); D.c('NUT',(0,0,352),'+z',8,0,12,"cut"); D.metal.append('NUT') if 0 else None
b='P04'; D.b(b,-45,45,-62,62,520,528); D.c(b,(0,0,519),'+z',23,0,10,"cut"); D.holes(b,(0,0,519),'+z',[(i,j) for i in(-15.5,15.5) for j in(-15.5,15.5)],3.4,0,10)
for y in(-42,42): D.c(b,(0,y,528),'+z',22,0,20); D.c(b,(0,y,519),'+z',15.1,0,30,"cut")
[D.c(b,(x,y,519),'+z',5.4,0,10,"cut") for x in(-36,36) for y in(-54,54)] if 0 else None; [D.c(b,(x,y,519),'+z',5.4,0,10,"cut") for x in(-36,36) for y in(-50,50)]
D.nema('LIFTMOTOR',(0,0,528),'-z',48,0); D.c('SCREW',(0,0,527.9),'-z',8,0,230); D.metal.append('SCREW')      # screw-shaft motor; the screw turns in the plunger's nut
D.b('LIFTMOTOR',-21.2,21.2,-21.2,21.2,480,481,"cut") if 0 else None
# P05 blank magazine: posts that line up a small stack of flat blanks over the frame
for a,m in((-1,'A'),(1,'B')):
    for s,n in((1,'L'),(-1,'R')): b=f'P05_{m}{n}'; D.b(b,a*142,a*146,s*100,s*150 if 0 else s*129,FZ+30 if 0 else FZ+36,FZ+100); D.b(b,a*122,a*146,s*125,s*130,FZ+12,FZ+100); D.c(b,(a*132,s*124,FZ+20),'+y' if s>0 else '-y',5.4,0,6,"cut")
D.b('BLANK',-140,140,-120,120,FZ+31,FZ+32.5); D.world('BLANK')
# slide under the table: a finger comes up through the slot and pushes the box along
D.bar('SLIDEBAR',-150,X1-20,-10,10,20,40); D.rail('XRAIL',(-140,0,40),'x',1040); D.block('XBLOCK',(-100,0,40),'x')
b='P06'; D.b(b,-118,-82,-14,14,53,59); D.b(b,-90,-84,-9,9,59,TZ+34); D.vpoly(b,[(0,0),(26,0),(0,44)],(-90,0,59),(-1,0),10); D.b(b,-84.0,-82,-9,9,59,TZ+34); D.holes(b,(-100,0,52),'+z',[(-10,-10),(10,-10),(-10,10),(10,10)],3.4,0,8); D.holes(b,(-100,0,56),'+z',[(-10,-10),(-10,10),(10,-10),(10,10)],6.4,0,14); D.b(b,-116,-86,14,44,53,59); D.b(b,-117,-85,38.8,40.5,54.8,59.1,"cut")
for x,n in((-146,'A'),(926,'B')): D.bar(f'SLIDETIE_{n}',x-14 if 0 else x-10,x+10,-130 if 0 else 10,130,20,40); D.bar(f'SLIDETIE2_{n}',x-10,x+10,-130,-10,20,40)
b='P07'; D.b(b,868,936,14,72,40,46); D.nema_holes(b,(893,46,40),'+z',6); [D.c(b,(926,y,39),'+z',5.4,0,8,"cut") for y in(24,62)]; D.nema('SLIDEMOTOR',(893,46,40),'+z',34,24); D.c('SLIDEPULLEY',(893,46,49),'+z',16,0,14); D.c('SLIDEPULLEY',(893,46,48),'+z',5,0,16,"cut"); D.metal.append('SLIDEPULLEY')
b='P16'; D.b(b,-156,-136,14,72,40,46); D.c(b,(-146,46,39),'+z',5.2,0,8,"cut"); [D.c(b,(-146,y,39),'+z',5.4,0,8,"cut") for y in(24,64)]; D.c('SLIDEIDLER',(-146,46,49),'+z',16,0,12); D.c('SLIDEIDLER',(-146,46,46),'+z',8,0,3); D.c('SLIDEIDLER',(-146,46,40),'+z',5,0,24); D.metal.append('SLIDEIDLER')
# P08 and P09 lid ploughs: curved rails that fold the lid over and hold it shut while the box slides past
for s,n in((1,'L'),(-1,'R')): D.bar(f'TOPPOST_{n}',440,460,s*130,s*150,100,300); D.bar(f'ENDPOST_{n}',X1-60,X1-40,s*130,s*150,100,300); D.bar(f'TOPRAIL_{n}',460,X1-60,s*130,s*150,280,300)
b='P08'; pts=[]; n=10; R0=70.
for i in range(n+1): t=pi/2*i/n; pts.append((R0*(1-sin(t)) ,R0*(1-cos(t))))
arc=[(470+R0-R0*sin(pi/2*i/n)-0,TZ+HB+2+R0-R0*cos(pi/2*i/n)) for i in range(n+1)]; out=[(x,z+6) if i==0 else (470+R0-(R0-6)*sin(pi/2*i/n),TZ+HB+2+R0-(R0-6)*cos(pi/2*i/n)) for i,(x,z) in enumerate(arc)]
D.vpoly(b,[(640,TZ+HB+2)]+arc+out[::-1]+[(640,TZ+HB+8)],(0,0,0),(1,0),60)
D.b(b,500,520,-129.5,129.5,TZ+HB+60 if 0 else 262,268) if 0 else None; [D.b(b,560,600,s*5 if 0 else s*26,s*30,TZ+HB+8,280) for s in(1,-1)]; D.b(b,560,600,-30,30,274,280); [D.c(b,(x,0,273),'+z',5.4,0,8,"cut") for x in(570,590)]
D.bar('PLOUGHBAR',570,590,-130,130,280,300)
for s,n in((1,'L'),(-1,'R')):
    b=f'P09_{n}'; D.poly(b,[(300,s*110),(400,s*(W/2+2)),(690,s*(W/2+2)),(690,s*(W/2+6)),(402,s*(W/2+6)),(302,s*114)][::s],TZ+.5,24) if 0 else D.poly(b,[(462,s*96),(520,s*(W/2+2)),(690,s*(W/2+2)),(690,s*(W/2+6)),(522,s*(W/2+6)),(464,s*100)][::s],TZ+.5,24); [D.b(b,x-12,x+12,s*(W/2+4),s*104,TZ,TZ+5) for x in(570,665)]; [D.c(b,(x,s*92,TZ-1),'+z',4.4,0,8,"cut") for x in(570,665)]
# P10 label head: a spring arm with a soft roller presses the label down as the box passes
b='P10'; Q=190
for t in(1,-1): D.vpoly(b,[(0,0),(16,0),(62,66),(62,86),(28,86),(0,20)],(652+Q,t*34.5,TZ+HB+8),(1,0),5); D.c(b,(660+Q,t*31,TZ+HB+16),'+y' if t>0 else '-y',6.2,0,8,"cut")
D.b(b,690+Q,714+Q,-37,37,268,280); [D.c(b,(702+Q,y,267),'+z',5.4,0,14,"cut") for y in(-20,20)]
D.bar('LABELBAR',692+Q,712+Q,-130,130,280,300)
D.c('P11',(660+Q,-31.5,TZ+HB+16),'+y',30,0,63); D.c('P11',(660+Q,-32,TZ+HB+16),'+y',6.4,0,65,"cut"); D.c('ROLLPIN',(660+Q,-40,TZ+HB+16),'+y',6,0,80); D.metal.append('ROLLPIN')
# label unit: a roll of peel-off labels runs down to a sharp edge just ahead of the roller; the backing turns back round the edge and is pulled up by a driven roller, so each label peels off onto the box
for x,n in((700,'A'),(780,'B')): D.bar(f'UNITBAR_{n}',x,x+20,-130,130,280,300)
for t,n in((1,'L'),(-1,'R')):
    b=f'P13_{n}'; D.vpoly(b,[(696,300),(696,392),(764,392),(808,330),(808,250),(834,198),(826,190),(801,206),(801,300)],(0,t*42,0),(1,0),6)
    D.b(b,696,724,t*39,t*70,300,306); D.b(b,780,801,t*39,t*70,300,306); [D.c(b,(x,t*58,299),'+z',5.4,0,8,"cut") for x in(710,790)]
    D.c(b,(735,t*38,360),'+y' if t>0 else '-y',8.2,0,8,"cut"); D.c(b,(784,t*38,330),'+y' if t>0 else '-y',22.5 if t>0 else 5.4,0,8,"cut"); [D.c(b,(x,t*38,z),'+y' if t>0 else '-y',3.4,0,8,"cut") for x,z in((812,222),(804,244))]
D.nema_holes('P13_L',(784,39,330),'+y',6); D.nema('LABELMOTOR',(784,45,330),'-y',34,24)
b='P14'; D.vpoly(b,[(796,252),(806,252),(833,192.5),(830,190.5),(796,240)],(0,0,0),(1,0),77.8); [D.c(b,(x,t*39,z),'-y' if t>0 else '+y',2.8,0,14,"cut") for x,z in((812,222),(804,244)) for t in(1,-1)]
D.c('P15',(784,-36,330),'+y',24,0,56); D.c('P15',(784,-37,330),'+y',5,0,58,"cut"); D.c('DRIVEROD',(784,-46,330),'+y',5,0,66); D.metal.append('DRIVEROD')
D.c('ROLLROD',(735,-50,360),'+y',8,0,100); D.metal.append('ROLLROD'); D.c('LABELROLL',(735,-30,360),'+y',70,0,60); D.c('LABELROLL',(735,-31,360),'+y',25,0,62,"cut"); D.world('LABELROLL')
def carton(b,x,open_=True):
    z=TZ; D.b(b,x-L/2,x+L/2,-W/2,W/2,z,z+HB); D.b(b,x-L/2+1.5,x+L/2-1.5,-W/2+1.5,W/2-1.5,z+1.5,z+HB+(1 if open_ else -1.5),"cut"); D.world(b)
carton('BOX_1',0+0); carton('BOX_2',260); carton('BOX_3',570+0,False); carton('BOX_4',850,False)
for i,(x,y) in enumerate(((225,-25),(260,20),(295,-20))): D.c(f'GOODS_{i}',(x,y,TZ+1.5),'+z',40,0,18); D.world(f'GOODS_{i}')
for b,f,o in(('P01_-120L','P01_table_block_x12','-Z'),('P02_BL','P02_forming_corner_A_x2','-Z'),('P02_BR','P02_forming_corner_B_x2','-Z'),('P03','P03_plunger','-Z'),('P04','P04_plunger_head_plate','-Z'),('P05_BL','P05_magazine_post_A_x2','+X'),('P05_BR','P05_magazine_post_B_x2','+X'),('P06','P06_push_finger','-Y'),('P07','P07_slide_motor_plate','-Z'),('P08','P08_lid_plough','+Y'),('P09_L','P09_side_guide_left','-Z'),('P09_R','P09_side_guide_right','-Z'),('P10','P10_roller_arm','+Z' if 0 else '+Y'),('P12_AL','P12_inner_table_block_x10','-Z'),('P13_L','P13_label_side_plate_motor','-Y'),('P13_R','P13_label_side_plate','+Y'),('P14','P14_peel_edge','+Y'),('P15','P15_label_drive_roller_TPU','+Y'),('P16','P16_slide_idler_plate','-Z'),('P11','P11_press_roller_TPU','+Y')): D.out(b,f,o)
po={'plunger down':{'move':[[['P03','ROD_R','ROD_L','NUT'],(0,0,TZ+1.6-330)]],'skip':['BLANK']},'push to filling':{'move':[[['P06','XBLOCK','BOX_1'],(260,0,0)]],'skip':['BOX_2','GOODS_0','GOODS_1','GOODS_2']},'push to closing':{'move':[[['P06','XBLOCK'],(925,0,0)]],'skip':['BOX_2','BOX_3','BOX_4']}}
D.finish(H,'box_packing_cell',second=[f'P12_{a}{b}' for a in 'ABCDE' for b in 'LR']+['P01_%d%s'%(x,n) for x in(-120,60,300,560,680,820) for n in 'LR']+['P04','P07','P13_L','P13_R','P16','P10','P11','P09_L','P09_R']+[f'P05_{a}{b}' for a in 'AB' for b in 'LR'],poses=po,colors={"#c79a63":['BOX_1','BOX_2','BOX_3','BOX_4','BLANK','LABELROLL'],"#2f5f9e":['GOODS_0','GOODS_1','GOODS_2']})
