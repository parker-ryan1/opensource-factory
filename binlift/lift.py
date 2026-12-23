"""Runs the bin lift station. python binlift/lift.py COM6 home | survey | take 1 0 | put bench 0        (needs: pip install pyserial)
Places: shelf level 0 or 1, or 'bench'; column 0, 1 or 2. The same Lift class runs in the simulation and in the factory controller."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from layout import *; from shop import Trouble,Usb
import math
OVER=14.; FEEL=LEVELS[1]-32.            # tray this much above the board while the hook passes over the bin's wall; tray height where the touch face meets the top board's front edge
class Lift:
    def __init__(s,m): s.m=m; s.holding=False; s.dx=s.twist=0.
    def z(s,p): return BENCH if p=='bench' else LEVELS[p]
    def home(s): s.m.go('HOME',180); s.holding=s.m.inputs()[1]
    def rest(s): s.m.go('MOVE X0'); s.m.go(f'MOVE Y0 Z{SAFE_Z}')
    def ready(s,p):
        if p!='bench' and not s.m.inputs()[2]: raise Trouble('no shelf in place')
    def edge(s,y):
        """where the shelf's front edge is, at this sideways position"""
        m=s.m; m.go(f'MOVE Y{y} Z{FEEL}'); m.go(f'MOVE X{FACE-EDGE-18}'); e=m.go(f'PROBE X{FACE-EDGE+14} F15'); x=FACE-float(m.do('STATUS').split()[2][1:]); m.go('MOVE X0')
        if 'nothing' in e: raise Trouble('shelf is not where it should be')
        return x
    def survey(s):
        """call once after a shelf is parked: feels its front edge at two points, so every pick and put is corrected for how it stands"""
        s.ready(0); a,b=s.edge(-122),s.edge(122); s.twist=-math.atan2(b-a,244); s.dx=(a+b)/2-26*abs(math.sin(s.twist))-EDGE
        if abs(math.degrees(s.twist))>5 or abs(s.dx)>10: raise Trouble(f'shelf is parked badly: {math.degrees(s.twist):.1f} degrees, {s.dx:.0f} mm')
    def spot(s,p,c):
        """middle of a bin's place, as the shelf really stands"""
        if p=='bench': return BIN_X,COLS[c]
        u,q=math.cos(s.twist),math.sin(s.twist); r=BIN_X-PARK; return PARK+s.dx+r*u-COLS[c]*q,r*q+COLS[c]*u
    def take(s,p,c):
        if s.holding: raise Trouble('already holding a bin')
        s.ready(p); m,z=s.m,s.z(p); x,y=s.spot(p,c); n=FACE-x-60; m.go(f'MOVE Y{y:.2f} Z{z+OVER}'); m.go(f'MOVE X{n-20:.2f}')
        e=m.go(f'PROBE X{min(n+9,REACH):.2f} F15')
        if 'nothing' in e: m.go('MOVE X0'); return False                            # empty place
        m.go(f'MOVE Z{z-STEP}'); m.go('MOVE X0 F40'); m.pause(.2)
        if not m.inputs()[1]: raise Trouble('the bin did not come onto the tray')
        s.holding=True; return True
    def put(s,p,c):
        if not s.holding: raise Trouble('no bin to put down')
        m,z=s.m,s.z(p); s.ready(p); x,y=s.spot(p,c); m.go(f'MOVE Y{y:.2f} Z{z+STEP}'); m.go(f'MOVE X{FACE-x-60:.2f} F40'); m.go(f'MOVE Z{z+OVER}'); m.go('MOVE X0'); m.pause(.2)
        if m.inputs()[1]: raise Trouble('the bin is still on the tray')
        s.holding=False
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    l=Lift(Usb(a[0])); l.holding=l.m.inputs()[1]; pl=lambda v:v if v=='bench' else int(v)
    if len(a)>2 and a[2]!='bench': l.survey()
    print({'home':l.home,'survey':l.survey,'rest':l.rest,'take':lambda:l.take(pl(a[2]),int(a[3])),'put':lambda:l.put(pl(a[2]),int(a[3]))}[a[1]]() or 'done')
