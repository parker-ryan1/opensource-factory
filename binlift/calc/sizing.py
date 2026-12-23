"""Bin lift station: motors, screws, beam and tipping. python binlift/calc/sizing.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../../common'); from sums import *
g=9.81; BIN=2.0; CAR=1.9; BEAM=2.2                      # kg: fullest bin, carriage with motor and rail, beam with side plates and motor [EST from CAD volumes at 35% infill]
F=(BIN+CAR+BEAM)*g; T=screw_torque(F,7,2)+.06           # whole load on one motor through two screws, plus bearings and belt
need('lift motor, 0.59 Nm hold, usable 0.35 at 600 rpm',.35/T,'>=',2,'x'); need('screws hold the load with the power off, friction 0.15',holds(7,2,.15),'>=',2,'deg'); need('screw speed at 20 mm/s against whip',whip_rpm(5.9,870)/600,'>=',1.3,'x'); need('screw buckling, both share',buckle(5.9,870)/(F/2),'>=',3,'x')
I=.7e4; need('beam sag, 2020 profile, 530 mm',deflect((BIN+CAR)*g,530,7e4,I),'<=',1,'mm'); need('tray twists the beam: overhang moment',(BIN*(400-312)+CAR*15)*g/1000,'<=',4,'Nm')
need('reach push, 20-tooth gear, 0.4 Nm motor at half',.2/.010/(BIN*g*.4+6),'>=',1.3,'x'); need('belt push sideways, 0.4 Nm motor at half',.2/.00637/((BIN+CAR)*.5+4),'>=',2,'x')
W=(7.5+BIN+CAR+BEAM)*g; tip=60*.8-W*(545-350)/1000/1.5                          # someone pulls at 60 N, 800 mm up; own weight counted at two thirds
print(f"     Unbolted it {'TIPS' if tip>0 else 'stays up'} with a 60 N pull at 800 mm, so the feet must be bolted down.")
need('pull on each of the two rear floor bolts',max(tip,0)/.40/2,'<=',500,'N')
need('travel time, low shelf to bench',(750-208)/20,'<=',30,'s'); end()
