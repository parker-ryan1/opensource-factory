"""Stock-counting mast: tipping and battery. python scout/calc/sizing.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common"); from sums import *
g=9.81; ROBOT=(9.5,.09); P=[('frame and legs',2.6,.17),('deck, plate and brackets',1.3,.21),('mast',1.35,.85),('cameras and lights',1.1,.85),('battery',1.8,.24),('computer and box',.5,.23)]; BAL=float(sys.argv[1]) if len(sys.argv)>1 else 4.; P.append(('steel ballast on the deck',BAL,.215))   # kg, height m [EST]
m=ROBOT[0]+sum(p[1] for p in P); z=(ROBOT[0]*ROBOT[1]+sum(p[1]*(p[2]+.012) for p in P))/m; mast=sum(p[1] for p in P); zm=sum(p[1]*p[2] for p in P)/mast
print(f"     robot and mast {m:.1f} kg, middle of the weight {z*1000:.0f} mm up; mast alone {mast:.1f} kg, {zm*1000:.0f} mm up"); half=.159; lng=.19            # wheels to the middle; casters to the middle
need('mast load against the robot limit',mast,'<=',15,'kg')
need('emergency stop at 3 m/s2, tipping forward over the caster',g*lng/z/3,'>=',2,'x'); need('floor slope of 3 degrees, sideways',math.degrees(math.atan(half/z))/3,'>=',5,'x')
need('hit a 5 mm bump at 0.3 m/s: energy to tip against energy it has',(math.hypot(z,lng)-z)*g/(.5*.3**2),'>=',5,'x'); need('push needed at the top (1.45 m), driving, sideways',m*g*half/1.45,'>=',20,'N'); need('push needed at the top, parked on its own feet',mast*g*.23/1.45,'>=',15,'N')
E=7e4; I=2*.7e4; need('top of the mast bends when it stops at 0.6 m/s2',(2.45/1.35*.6)*1250**3/8/E/I*1.0,'<=',3,'mm'); need('mast shakes at least this fast',.56*math.sqrt(E*1e6*I*1e-12/(2.45/1.25*1.25**4)),'>=',3,'Hz')
need('run time, 12 V 12 Ah LiFePO4 at 80 percent, 35 W',12.8*12*.8/35,'>=',3,'h'); need('blur: 0.15 m/s at 2 ms light flash',.15*2,'<=',.5,'mm'); end()
