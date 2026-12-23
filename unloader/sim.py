"""Tests the print farm unloader: its real control code moving pretend sheets. python unloader/sim.py"""
import sys,os,random; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from unloader import *; from shop import Sim
ALL=BEDS+CLEAN+DONE
class World:
    """sheets: height -> name, or on the tray. A sheet moves only while the jaw holds its tab"""
    def __init__(s,R): s.at={z:f'new{i}' for i,z in enumerate(CLEAN)}; s.at.update({b:f'print{i}' for i,b in enumerate(BEDS)}); s.tray=None; s.held=False; s.x=0; s.hit=[]; s.pz=None; s.shut=False; s.slip=False; s.src=None; s.j={z:R.uniform(-.4,.4) for z in ALL}
    def inputs(s,m): return [s.tray is not None and s.x<20,False,False]
    def say(s,t): t in s.hit or s.hit.append(t)
    def moved(s,m,dt):
        X,Z=m.pos('X'),m.pos('Z'); shut=bool(m.on[1]); g=Z+JAW; m.slice=20
        if X>40:                                                                 # the jaw is past the front of the rack and printers
            z=min(ALL,key=lambda q:abs(q-Z-3)); lo,hi=(z-7.2,z+PEEL+2) if z in BEDS else (z-7.2,z+3)
            if not lo<=Z<=hi: s.say(f'jaw at a wrong height, tray {Z:.0f}')
            if z not in BEDS:
                up=min([q for q in ALL if q>z+1],default=9999)
                if up in s.at and Z+13+5>up: s.say('jaw touched the sheet above')      # upper jaw tip, open 5 mm
        if shut and not s.shut and X>REACH-6:
            z=min(ALL,key=lambda q:abs(q-g))
            if z in s.at and s.tray is None and abs(z+s.j[z]-g)<2.5 and not s.slip: s.tray=s.at.pop(z); s.held=True; s.src=z
        if not shut and s.shut and s.held:
            s.held=False
            if X>REACH-6:
                z=min(ALL,key=lambda q:abs(q-Z)); 
                if abs(z-Z)>4: s.say('sheet dropped')
                if z in s.at: s.say('sheet pushed onto another')
                s.at[z]=s.tray; s.tray=None
        if s.held: s.x=X
        s.shut=shut
def run(seed):
    R=random.Random(seed); w=World(R); m=Sim('unloader',w,[R.uniform(0,40),R.uniform(300,1100)]); u=Unloader(m); err=''; T=[]; n=0
    try:
        u.home()
        for k in range(6):
            for i in R.sample((0,1),2):
                old,t=w.at[BEDS[i]],m.t; u.swap(i); T.append(m.t-t); n+=1; assert w.at[BEDS[i]].startswith('new'),'printer did not get a clean sheet'; assert old in[w.at.get(z) for z in DONE],'finished sheet is not in the rack'
            for z in DONE: w.at.pop(z,None)
            for j,z in enumerate(CLEAN): w.at[z]=f'new{k}{j}'
            u.refill()
    except(Trouble,AssertionError) as e: err=str(e)
    return n,T,w.hit,err
def faults():
    P=[]
    def new(): w=World(random.Random(3)); m=Sim('unloader',w,[10,600]); u=Unloader(m); u.home(); return w,m,u
    def bad(n,f):
        try: f(); P.append((n,False))
        except Trouble as e: P.append((n,str(e)))
    w,m,u=new(); u.swap(0); u.swap(1); bad('rack of finished sheets is full',lambda:u.swap(0)); w,m,u=new(); u.clean=[0]*4; bad('no clean sheets',lambda:u.swap(0)); P.append(('and it leaves the print alone',w.at[BEDS[0]]=='print0'))
    w,m,u=new(); w.slip=True; bad('jaw slips off the tab',lambda:u.swap(0)); w,m,u=new(); w.at.pop(CLEAN[0]); bad('a clean sheet is missing',lambda:u.swap(1))
    P.append(('refuses to move up with the jaw out',(m.go('MOVE X0'),m.go('MOVE Z500'),m.go('MOVE X100'),m.ask('MOVE Z600'))[-1].startswith('ERR')))
    for n,do in(('E-stop while holding a sheet',lambda q:setattr(q,'power',False)),('guard opened',lambda q:setattr(q,'door',False)),('lift belt or worm slips',lambda q:setattr(q,'jam',2))):
        w,m,u=new(); f=[0]
        def h(q):
            if not f[0] and w.held and w.x<1 and q.pos('Z')<600: f[0]=1; do(q)
        m.hook=h; bad(n,lambda:u.swap(0)); z=list(m.r); m.run(1); P.append((n+': stays still, jaw signal off',bool(f[0]) and max(abs(a-b) for a,b in zip(z,m.r))<.01 and not m.on[1]))
    return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; __import__('shop').build('unloader')
    with ProcessPoolExecutor(6) as e: f=e.submit(faults); R=list(e.map(run,range(1,9))); F=f.result()
    T=[x for r in R for x in r[1]]; bad=[h for r in R for h in r[2]]+[r[3] for r in R if r[3]]; print(f"{sum(r[0] for r in R)} sheets swapped, {sum(T)/max(1,len(T))/60:.1f} minutes each, slowest {max(T,default=0)/60:.1f}"); print('problems:',sorted(set(bad)) or 'none')
    for a,b in F: print('ok  ' if b else 'FAIL',a,'' if b is True else f'-> {b}')
    sys.exit(bool(bad or not all(b for _,b in F)))
