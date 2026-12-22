"""Motor, battery, lift, axle and tipping sums. python cart/calc/sizing.py"""
import math,os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from cart_layout import *
g=9.81; bad=0
def chk(n,v,op,lim,u):
    global bad; ok=v<=lim if op=='<=' else v>=lim; bad+=not ok; print(f"{'ok  ' if ok else 'FAIL'} {n:58} {v:8.2f} {op} {lim:g} {u}")
GOODS=10.; SHELF_KG=5.; ROBOT=9.5; M=GOODS+SHELF_KG+ROBOT; r=WHEEL_D/2000   # kg. ROBOT and SHELF_KG are estimates: weigh yours
RATED=0.98; STALL=2.65; NOLOAD=150.; V=0.4                                  # 37D 70:1 12 V gearmotor, maker's figures: confirm when buying
roll=.03*M*g; slope=M*g*math.sin(math.radians(2)); acc=M*.4; F=roll+slope+acc; T=F*r/2; rpm=NOLOAD*(1-T/STALL)
print(f"moving mass {M} kg; push {F:.1f} N = rolling {roll:.1f} + 2 deg slope {slope:.1f} + speeding up {acc:.1f}")
chk('torque per drive motor, all at once',T,'<=',RATED,'N m'); chk('speed the motor can hold at that torque',rpm*math.pi*WHEEL_D/60000,'>=',V,'m/s')
chk('grip needed at the drive wheels',F/(M*g*.8),'<=',.4,'(rubber on concrete about 0.5+)')
P=roll*V/.4+6; chk('hours on a 12.8 V 6 Ah pack, driving half the time',12.8*6*.8/(P*.5+3),'>=',4,'h')
W=M*g; chk('axle bending stress, load doubled for bumps',32*W*.028/(math.pi*.008**3)/1e6,'<=',200,'MPa'); chk('outer bearing force, load doubled',W*.053/.025,'<=',1370,'N')
lift=(GOODS+SHELF_KG+1)*g; lead=.002; dm=.007; mu=.2; k=(mu*math.pi*dm+lead)/(math.pi*dm-mu*lead)
TL=lift*1.3*dm/2*k*1.25; chk('lift motor torque, 30 % off centre and belt loss',TL,'<=',.295,'N m (half of a 0.59 N m motor)')
chk('screws hold with the power off: greased friction angle',math.degrees(math.atan(.1)),'>=',math.degrees(math.atan(lead/(math.pi*dm))),'deg (thin margin; if it slips the shelf settles onto its feet)')
chk('push on one lift screw bearing, load off centre',lift*.5,'<=',600,'N')
chk('time to lift',STROKE/8,'<=',4,'s')
def cg(shelfz,x=0): return (GOODS*x)/M,(GOODS*shelfz+SHELF_KG*220+ROBOT*75)/M
top=LEVELS[1]+26+40; reach=CASTER_X-22
for a in(1.,3.): c=cg(top); chk(f'full load on the top shelf, stopping at {a:g} m/s2',c[1]*a/g,'<=',reach,'mm')
c=cg(top,150); chk('all goods at one end of the top shelf, 1 m/s2',c[0]+c[1]/g,'<=',reach,'mm'); chk('all goods on one side, turning',c[0]+c[1]*.05,'<=',WHEEL_Y,'mm')
chk('goods off centre stay over the lift plate',GOODS*150/(GOODS+SHELF_KG),'<=',PLATE_D/2-15,'mm')
chk('stopping distance from 0.4 m/s at 0.6 m/s2 plus 0.1 s delay',(.16/1.2+.04)*1000,'<=',300,'mm'); chk('energy in a bump at 0.4 m/s, loaded',.5*M*.16,'<=',4,'J')
chk('space under the shelf before lifting',PAD_Z-PLATE_TOP-7,'>=',4,'mm above the cone'); chk('shelf lifts off the floor by',PLATE_TOP+STROKE-PAD_Z,'>=',8,'mm')
chk('gap from robot side to shelf leg',SHELF-LEG-BODY_Y,'>=',30,'mm'); chk('gap to a parked shelf next door while turning',GRID-SHELF-math.hypot(SHELF,SHELF),'>=',100,'mm')
print('all sums pass' if not bad else f'{bad} FAILED'); sys.exit(bad>0)
