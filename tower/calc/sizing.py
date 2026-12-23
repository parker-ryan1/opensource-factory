"""Storage tower: lift, beam, rack and floor bolts. python tower/calc/sizing.py. Weights are estimates: weigh yours."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common"); from sums import *
g=9.81; BIN=2.0; CAR=1.9; BEAM=2.8; F=(BIN+CAR+BEAM)*g; T=screw_torque(F,7,2)+.08     # kg
need('lift motor, 0.59 Nm hold, usable 0.35 at 600 rpm',.35/T,'>=',2,'x'); need('screws hold the load with the power off, friction 0.15',holds(7,2,.15),'>=',2,'deg'); need('screw buckling, both share',buckle(5.9,870)/(F/2),'>=',3,'x'); need('screw speed at 20 mm/s against whip',whip_rpm(5.9,870)/600,'>=',1.3,'x')
need('beam sag, 2020 profile, 774 mm',deflect((BIN+CAR)*g,774,7e4,.7e4),'<=',1,'mm'); need('belt push sideways, 0.4 Nm motor at half',.2/.00637/((BIN+CAR)*.5+4),'>=',2,'x')
row=5*BIN*g; need('rack rail sag, one 2020 rail, 610 mm, half a full level spread out',deflect(row/2*.625,610,7e4,.7e4),'<=',1,'mm'); need('shelf board bend between rails, 6 mm ply, 120 mm',5*(BIN*g/120)*120**4/384/6000/(104*6**3/12),'<=',1,'mm')
need('bracket T02 shear on its M5 bolt and slot, a quarter level each',row/4,'<=',150,'N')
rack=8.; W=(rack+30*BIN)*g; h=(208+500/2)/1000; print(f"     full rack {rack+30*BIN:.0f} kg, middle of its weight {h*1000:.0f} mm up")
empty=(rack+9)*g; tip=100*.8-empty*.13*.67; print(f"     Unbolted and empty it {'TIPS' if tip>0 else 'stays up'} with a 100 N pull at 800 mm, so bolt it down.")
need('pull on each of two floor bolts, full of bins on the top rows only, 100 N pull',max(100*.8-empty*.13*.67,0)/.45/2,'<=',500,'N'); end()
