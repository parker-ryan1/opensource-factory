"""Tests the box packing cell's program and control code with pretend boxes. It does not test how cardboard folds. python packer/sim.py"""
import sys,os,random; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from packer import *; from shop import Sim
class World:
    def __init__(s,R): s.R=R; s.blank=False; s.box=None; s.full=False; s.wait=0; s.out=[]; s.hit=[]; s.person=True; s.strip=R.uniform(5,50); s.pt=0; s.pp=999; s.lab=0; s.rate=[]; s.ps=0; s.jam=False; s.empty=False; s.stick=False; s.press=0; s.first=None
    def say(s,t): t in s.hit or s.hit.append(t)
    def inputs(s,m): return [s.blank,s.press>0,s.box is not None and abs(s.box-260)<8]
    def touch(s,m):
        if s.empty: return None
        g=(-s.strip)%62; return ('T',m.pos('T')+(g if g>1.5 else 0) if (s.strip%62)>2 else m.pos('T'),1)          # 60 mm labels, 2 mm gaps
    def moved(s,m,dt):
        m.slice=5 if m.pos('S')>700 else 25; P,S,T=m.pos('P'),m.pos('S'),m.pos('T'); s.press=max(0,s.press-dt)
        if T>=s.pt: s.strip+=T-s.pt
        else: s.strip+=0
        if m.on[0] and s.person:
            s.wait+=dt
            if s.wait>4:
                s.wait=0
                if s.box is None: s.blank=True
                else: s.full=True; s.press=2
        if s.pp<999 and P>30 and S>1 and(P>s.pp or abs(S-s.ps)>1e-6): s.say('plunger met the slide')
        if P>208 and s.blank and not s.stick:
            if s.box is not None: s.say('formed a box on top of another')
            s.blank=False; s.box=0.; s.full=False; s.lab=0; s.first=None
        if s.box is not None and S-2>s.box and S>s.ps and not(s.jam and S>150):
            s.box=S-2
            if S>270 and not s.full: s.say('open box left without goods')
        d=T-s.pt
        if d>1e-6 and s.box is not None and S>s.ps+1e-6:
            front=s.box+80; s.first=front if s.first is None else s.first; s.lab+=d; s.rate.append(d/(S-s.ps))
        s.pt=T; s.ps=S; s.pp=P
        if s.box is not None and s.box>925: s.out.append((s.lab,s.first,s.full)); s.box=None
def run(seed):
    R=random.Random(seed); w=World(R); m=Sim('packer',w,[R.uniform(0,100),R.uniform(0,400),0]); p=Packer(m); err=''; t=0
    try:
        p.home(); w.pt=0; t=m.t
        for _ in range(5): p.box()
        for lab,first,full in w.out: assert full and abs(lab-60)<.5 and abs(833-first)<25,f'label went on wrong: {lab:.1f} mm, starts at {833-first:.0f}'
        assert len(w.out)==5,'a box went missing'; assert max(abs(r-1) for r in w.rate)<.05,'label and box moved at different speeds'
    except(Trouble,AssertionError) as e: err=str(e)
    return len(w.out),(m.t-t)/5,w.hit,err
def faults():
    P=[]
    def new(): w=World(random.Random(1)); m=Sim('packer',w,[10,10,0]); p=Packer(m); p.home(); return w,m,p
    def bad(n,f):
        try: f(); P.append((n,False))
        except Trouble as e: P.append((n,str(e)))
    w,m,p=new(); w.person=False; bad('nobody comes',p.box); w,m,p=new(); w.stick=True; bad('blank is not pushed through',p.box); w,m,p=new(); w.jam=True; bad('box jams on the way',p.box); w,m,p=new(); w.empty=True; bad('labels run out',p.box)
    w,m,p=new(); m.go('MOVE S200'); P.append(('plunger will not drop with the slide out',m.ask('MOVE P100').startswith('ERR'))); m.go('MOVE S0'); m.go('MOVE P50'); P.append(('slide will not move with the plunger down',m.ask('MOVE S100').startswith('ERR')))
    for n,do in(('E-stop while pressing',lambda q:setattr(q,'power',False)),('guard opened while pressing',lambda q:setattr(q,'door',False))):
        w,m,p=new(); f=[0]
        def h(q):
            if not f[0] and q.pos('P')>100: f[0]=1; do(q)
        m.hook=h; bad(n,p.box); z=list(m.r); m.run(1); P.append((n+': stays still afterwards',bool(f[0]) and max(abs(a-b) for a,b in zip(z,m.r))<.01))
    return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; __import__('shop').build('packer')
    with ProcessPoolExecutor(6) as e: f=e.submit(faults); R=list(e.map(run,range(1,9))); F=f.result()
    bad=[h for r in R for h in r[2]]+[r[3] for r in R if r[3]]; print(f"{sum(r[0] for r in R)} boxes, {sum(r[1] for r in R)/len(R):.0f} s each with a quick person"); print('problems:',sorted(set(bad)) or 'none')
    for a,b in F: print('ok  ' if b else 'FAIL',a,'' if b is True else f'-> {b}')
    sys.exit(bool(bad or not all(b for _,b in F)))
