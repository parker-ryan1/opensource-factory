"""Box packing cell: folding, pushing, label feed. python packer/calc/sizing.py. Cardboard figures are ASSUMED (1.5 mm E-flute, creased)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common"); from sums import *
g=9.81; CREASE=1.0; per=2*(160+120)/1000; need_f=CREASE*per/.030*1.0; fold=need_f+2*.3*need_f; print(f"     ASSUMED {CREASE} Nm a metre of crease: {fold:.0f} N to fold four walls, with rubbing. Test with a hand scale; the limit is 100 N.")
T=screw_torque(fold,7,8); need('plunger motor, 0.59 Nm at 0.35, 8 mm lead screw',.35/(T+.04),'>=',2,'x'); need('screw buckling, 200 mm hanging',buckle(6.2,200*2)/fold,'>=',3,'x'); need('stroke time at 60 mm/s',210/60,'<=',5,'s')
BOX=1.0; drag=BOX*g*.4+8+10; need('slide belt, 0.59 Nm at 0.35, box 1 kg, plough 8 N, roller 10 N',.35/.00637/drag,'>=',2,'x'); need('finger bend, 8 mm thick, 70 mm tall',drag*70*6/(18*8**2)/1.0,'<=',15,'MPa')
need('head bar bend, two 2020, 260 mm',deflect(fold/2,260,7e4,.7e4),'<=',.2,'mm'); need('label drive, 0.4 Nm at half, 12 mm roller radius, backing drag 6 N',.2/.012/6,'>=',2,'x'); end()
