"""Runs the counting and bagging machine. python bagger/bagger.py COM6 20 [bags]     (needs: pip install pyserial)
Hang a bag on the funnel, and it counts 20 parts in and seals it. Take the bag away and hang the next."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from shop import Trouble,Usb
SLOTS=12; STEP=360/SLOTS; SEAL,HEAT=1,2; PRESS=2.5
class Bagger:
    def __init__(s,m): s.m=m; s.a=0.
    def home(s):
        """turns slowly until the eye has seen a whole notch go by, then stops with that notch over it: a slot is then over the hole"""
        m=s.m; m.set(SEAL,0); m.pause(1.); m.go('HOME'); a=0.; edge=[]; was=m.inputs()[1]
        while len(edge)<2:
            a+=.5; m.go(f'MOVE A{a:.1f} F15'); now=m.inputs()[1]
            if now and not was: edge=[a]
            if was and not now and edge: edge.append(a)
            was=now
            if a>80: raise Trouble('the slot eye sees no notches: clean it or check its gap')
        m.go(f'MOVE A{sum(edge)/2-.25:.2f} F15'); m.go('HOME'); s.a=0.         # HOME here just calls this spot 0
    def step(s):
        m=s.m
        if s.a>3500: m.go('HOME'); s.a=0.
        s.a+=STEP; n=m.count(); m.go(f'MOVE A{s.a:.0f}'); m.pause(.12)
        if not m.inputs()[1]: raise Trouble('the disc has slipped or jammed: the slot eye should see a notch now')
        return m.count()-n
    def hot(s):
        s.m.set(HEAT,1); t=0
        while not s.m.inputs()[3]:
            s.m.pause(1); t+=1
            if t>240: s.m.set(HEAT,0); raise Trouble('the sealing bar is not getting hot: check its thermal fuse')
    def bag(s,n):
        """counts n parts into the hung bag and seals it. Returns how many went in: now and then two fall together at the end"""
        m=s.m
        if not m.inputs()[2]: raise Trouble('no bag on the funnel')
        got=empty=0
        while got<n:
            x=s.step(); got+=x; empty=0 if x else empty+1
            if empty>=2*SLOTS: raise Trouble(f'{got} counted, then nothing for two turns: the hopper is empty or jammed')
            if not m.inputs()[2]: raise Trouble(f'the bag came off after {got} parts')
        s.hot(); m.set(SEAL,1); m.pause(1.+PRESS); m.set(SEAL,0); m.pause(1.); return got
    def change(s,limit=600):
        for want in(False,True):
            t=0
            while s.m.inputs()[2]!=want:
                s.m.pause(.5); t+=.5
                if t>limit: s.m.set(HEAT,0); raise Trouble('waited too long for a new bag')
        s.m.pause(1.5)
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    b=Bagger(Usb(a[0])); n=int(a[1])
    try:
        b.home()
        for i in range(int(a[2]) if len(a)>2 else 1):
            if i: b.change()
            g=b.bag(n); print(f'bag {i+1}: {g} parts'+('' if g==n else f', {g-n} TOO MANY: put it aside'))
    except Trouble as e: sys.exit(f'STOPPED: {e}')
    finally: b.m.ask(f'SET {HEAT} 0')
