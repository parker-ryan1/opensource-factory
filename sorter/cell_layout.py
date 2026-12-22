"""The one place for sizes shared by CAD, vision, control code and simulation. mm and degrees, arm base centre at 0,0, bench at z=0."""
import math
BELT_X=280.; BELT_TOP=61.; BELT_W=110.; ROLL_Y=235.; ROLL_D=31.; BELT_T=1.5
MM_PER_REV=math.pi*(ROLL_D+BELT_T)             # belt travel for one roller turn
CAM_Y=-110.; CAM_Z=355.; FOV=160.              # camera looks straight down at (BELT_X,CAM_Y), square view on the belt
PICK_Y=45.                                     # where the belt stops a part for the arm
PART_H=20.; TIP=11.2; PAD_OFF=10.              # part height; finger length past the grip point; finger pads sit this far off the tool axis
PICK_Z=BELT_TOP+TIP+5.; TRAVEL_Z=140.; DROP_Z=95.
CLASSES=['gear','bracket','bushing','reject']; GRIP_W=[44.,30.,36.]; OPEN=30.
BIN_R=290.; BIN_AZ=[68.,94.,120.]; BIN=(120.,104.,50.)   # radial, tangential, height
END_BIN=(BELT_X,335.)
def bin_xy(k): a=math.radians(BIN_AZ[k]); return BIN_R*math.cos(a),BIN_R*math.sin(a)
def gear_outline(n=20,m=2.,miss=()):
    """simple trapezoid teeth, 44 mm outside"""
    p=[]
    for i in range(n):
        a=2*math.pi*i/n; w=2*math.pi/n
        for f,r in((-.25,m*n/2-1.25*m),(-.14,m*n/2+m),(.14,m*n/2+m),(.25,m*n/2-1.25*m)):
            rr=min(r,m*n/2-3.2*m) if i in miss else r; p.append((rr*math.cos(a+f*w),rr*math.sin(a+f*w)))
    return p
BRACKET=[(-25,-15),(25,-15),(25,15),(17,15),(17,-7),(-17,-7),(-17,15),(-25,15)]
