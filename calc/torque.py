"""Torque budget. Masses in kg at x mm from the shoulder axis, arm horizontal. Edit MASS after weighing real parts."""
import json,os,sys
from math import *
g=9.81; K=0.0980665
L1,L2,L3=215,175,160
S,E,W,T=0,L1,L1+L2,L1+L2+L3
MASS=[("upper arm structure",.62,95,'J2'),("J3 servo DS51150",.175,E+20,'J3'),("forearm structure",.42,E+85,'J3'),
("J4 servo DS5160",.160,W-20,'J3'),("wrist yoke+roll cap+bearings",.17,W+55,'J4'),("J5 servo DS3235",.060,W+50,'J4'),
("flange+gripper structure",.17,W+125,'J4'),("gripper servo DS3235",.060,W+120,'J4'),("cables, screws",.10,E+60,'J3')]
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cad_masses.json')
if os.path.exists(f): MASS=[tuple(m) for m in json.load(open(f))]
order={'J2':0,'J3':1,'J4':2}
def M(axis,j,pay,xp):
    return sum(m*g*(x-axis)/1e3 for n,m,x,o in MASS if order[o]>=order[j])+pay*g*(xp-axis)/1e3
inert=lambda ax,j,pay:sum(m*((x-ax)/1e3)**2 for n,m,x,o in MASS if order[o]>=order[j])+pay*((T-ax)/1e3)**2
if __name__=="__main__":
    print("moving mass %.2f kg"%sum(m[1] for m in MASS))
    a=2.0
    print("J1 I=%.2f kgm2, a=%.1f rad/s2 +0.3 Nm friction"%(inert(0,'J2',1.5),a))
    rows=[("J1 yaw","DS5160 @7.4V",65,inert(0,'J2',1.5)*a+.3),
    ("J2 shoulder","2x DS51150 @12V",284,M(S,'J2',1.5,T)),("J3 elbow","DS51150 @12V",142,M(E,'J3',1.5,T)),
    ("J4 wrist","DS5160 @7.4V",65,M(W,'J4',1.5,T)),("J5 roll, 30mm offset","DS3235 @7.4V",35,1.5*g*.03+.05)]
    for n,s,kg,r in rows: print(f"{n:22}{s:18} avail {kg*K:6.2f}  req {r:6.2f} Nm = {r/K:6.1f} kgcm  SF {kg*K/r:.2f}")
    print("unladen J2 moment %.2f Nm"%M(S,'J2',0,T))
    # 3 kg, tool vertical: gripper+payload hang under the wrist
    r=275; pay=3
    arm=sum(m*g for n,m,x,o in MASS if o=='J4')
    for xe in (75,100,115,130):
        lf=r-xe; fore=sum(m*g*(x-E)/1e3*lf/L2 for n,m,x,o in MASS if o=='J3')
        t3=fore+(arm+pay*g)*lf/1e3
        up=sum(m*g*(x)/1e3*xe/L1 for n,m,x,o in MASS if o=='J2')
        t2=up+sum(m*g for n,m,x,o in MASS if o=='J3')*xe/1e3+t3+(arm+pay*g)*xe/1e3
        print(f"3kg @275 tool-down, elbow x={xe}: J3 {t3:.2f} SF {142*K/t3:.2f}; J2 {t2:.2f} SF {284*K/t2:.2f}")
    # counterbalance spring (pair), h=70 d=45, L0=50 k=2.0 N/mm
    for th in (-20,0,30,60,90):
        psi=radians(90-th);L=sqrt(70**2+45**2-2*70*45*cos(psi));F=max(0,2.0*(L-50));t=2*F*70*45*sin(psi)/L/1e3
        print(f"spring th={th}: L={L:.1f} F={F:.0f}N each, torque {t:.2f} vs unladen {M(S,'J2',0,T)*cos(radians(th)):.2f}")
    t=M(S,'J2',1.5,T); print("GT2 check: belt pull for shoulder on 60T pulley = %.0f N (6 mm GT2 working tension ~ 100-150 N [EST])"%(t/(60*2/2/pi/1e3)))
    for n,res in (("180deg servo, PCA9685 50Hz",20000/4096/(2000/180)),("270deg servo, PCA9685 50Hz",20000/4096/(2000/270)),("180deg, 200Hz",5000/4096/(2000/180)),("180deg deadband 3us",3/(2000/180))):
        print(f"{n}: {res:.2f} deg -> {radians(res)*550:.1f} mm at 550")
