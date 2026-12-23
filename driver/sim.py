"""Tests the screwdriving robot: its real control code driving pretend screws. python driver/sim.py"""
import sys,os,random; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from driver import *; from shop import Sim
class World:
    """a screw turns in at 1 mm/s while the driver runs and the bit presses on it"""
    def __init__(s,R,holes): s.R=R; s.holes=holes; s.rack=set(range(len(RACK))); s.held=False; s.deep=None; s.h=None; s.hit=[]; s.done={}; s.tight=False; s.push=0; s.leak=False; s.drop=False
    def say(s,t): t in s.hit or s.hit.append(t)
    def at(s,m): return m.pos('X'),BITY-m.pos('Y')
    def inputs(s,m): s.pr=s.push>5; return [s.held or(s.h is not None and bool(m.on[PUMP])),s.tight]
    def touch(s,m): return ('Z',m.pos('Z')-(5-s.push)-.001 if s.push<5 else m.pos('Z'),-1) if s.h is not None else None
    def moved(s,m,dt):
        m.slice=20; x,y=s.at(m); z=TIP+m.pos('Z')                                 # bit tip if the springs are not pressed
        if s.held and s.drop and z>160: s.held=False
        if s.h is None and not s.held and m.on[PUMP] and not s.leak:
            for i in list(s.rack):
                if math.hypot(RACK[i][0]-x,RACK[i][1]-y)<.6 and abs(z-RACKTOP-HEX)<.6: s.rack.discard(i); s.held=True
        if s.h is None and s.held:
            for k,(hx,hy,top,L,kind) in enumerate(s.holes):
                if math.hypot(hx-x,hy-y)<.8 and z-HEX-L<=TABLE+top: s.h=k; s.held=False; s.deep=0.
            if s.h is None and z-HEX-10<TABLE+20 and x<80: s.say('screw hit something')
        s.tight=False
        if s.h is not None:
            hx,hy,top,L,kind=s.holes[s.h]; head=TABLE+top+L-s.deep+HEX; s.push=max(0,head-z); limit=2. if kind=='crossed' else L-1.2 if kind=='nearly' else L
            if z>head+.5: s.done[s.h]=s.deep; s.h=None; s.push=0; return
            if m.on[DRIVE] and s.push>0:
                if s.deep<limit: s.deep=min(limit,s.deep+1.0*dt)
                else: s.tight=kind!='stripped'
            if s.push>6: s.say('pressed past the end of the springs')
def job(R,n): return [(R.uniform(-60,60),R.uniform(-100,-10),R.uniform(36.5,43),R.choice((6.,8.,10.,12.))) for _ in range(n)]
def run(seed):
    R=random.Random(seed); J=job(R,12); w=World(R,[(*j,'good') for j in J]); m=Sim('driver',w,[R.uniform(-100,100),R.uniform(-80,80),R.uniform(-10,15)]); d=Driver(m); err=''; r=[]
    try: d.home(); t=m.t; r=d.run(J); err='' if all(abs(w.done.get(k,0)-j[3])<.05 for k,j in enumerate(J)) else f'not all driven home {w.done}'
    except(Trouble,AssertionError) as e: err=str(e); t=0
    return r,(m.t-t)/12,w.hit,err
def faults():
    P=[]; G=(0.,-50.,40.,10.)
    def new(kind='good'): w=World(random.Random(1),[(*G,kind)]); m=Sim('driver',w,[0,0,5]); d=Driver(m); d.home(); return w,m,d
    def bad(n,f):
        try: P.append((n,f() or False))
        except Trouble as e: P.append((n,str(e)))
    for k in('crossed','nearly','stripped'): w,m,d=new(k); r=d.run([G])[0]; P.append((f'{k} thread is reported',r if r!='ok' else False))
    w,m,d=new(); w.leak=True; bad('suction leaks',lambda:d.run([G])); w,m,d=new(); w.drop=True; bad('screw drops off',lambda:d.run([G])); w,m,d=new(); w.rack.discard(0); P.append(('one gap in the rack is skipped',d.run([G])==['ok'])); w,m,d=new(); d.next=len(RACK); bad('rack is empty',lambda:d.run([G]))
    for n,j in(('out of reach',(0,40,40,10)),('part too low',(0,-50,10,10)),('part too tall',(0,-50,70,10))): w,m,d=new(); bad(n,lambda:d.run([j]))
    P.append(('will not slide with the head down',(m.go('MOVE Z0'),m.ask('MOVE X10'))[-1].startswith('ERR')))
    for n,do in(('E-stop while driving',lambda q:setattr(q,'power',False)),('guard opened while driving',lambda q:setattr(q,'door',False))):
        w,m,d=new(); f=[0]
        def h(q):
            if not f[0] and w.h is not None and w.deep>3: f[0]=1; do(q)
        m.hook=h; bad(n,lambda:d.run([G])); z=list(m.r); m.run(1); P.append((n+': stays still, driver and pump off',bool(f[0]) and max(abs(a-b) for a,b in zip(z,m.r))<.01 and not m.on[DRIVE] and not m.on[PUMP]))
    return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; __import__('shop').build('driver')
    with ProcessPoolExecutor(6) as e: f=e.submit(faults); R=list(e.map(run,range(1,17))); F=f.result()
    bad=[h for r in R for h in r[2]]+[r[3] for r in R if r[3]]+[x for r in R for x in r[0] if x!='ok']; print(f"{sum(len(r[0]) for r in R)} screws driven, {sum(r[1] for r in R)/len(R):.0f} s each"); print('problems:',sorted(set(bad)) or 'none')
    for a,b in F: print('ok  ' if b else 'FAIL',a,'' if b is True else f'-> {b}')
    sys.exit(bool(bad or not all(b for _,b in F)))
