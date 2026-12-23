"""Tests the storage tower: its real control code moving pretend bins. python tower/sim.py"""
import sys,os,math,random,importlib.util as IU; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim',H+'/../binlift']
from layout import *; from tower import *; from shop import Sim
_=IU.spec_from_file_location('sim_lift',H+'/../binlift/sim.py'); BL=IU.module_from_spec(_); sys.modules['sim_lift']=BL; _.loader.exec_module(BL)      # the bin lift's pretend world, reading the tower's sizes
class World(BL.World):
    def new_shelf(s,*a): s.dx=s.dy=s.yaw=0.
    def add(s,x,y,a,z): b=BL.Bin(x,y,math.radians(a),z); s.bins.append(b); return b
    def inputs(s,m): return [any(b.on=='tray' and b.x>TRAY_X-20 for b in s.bins)]
    def moved(s,m,dt):
        super().moved(m,dt); X,Z=m.pos('X'),m.pos('Z')
        if FACE-X-10<EDGE:                                                     # hook is in the rack: its top must clear the rail above, the tray stays outside
            for z in LEVELS:
                if Z+14<z and Z+55>z-26: s.say('hook hit a rail')
def run(seed,n=40):
    R=random.Random(seed); w=World(R); m=Sim('tower',w,[R.uniform(0,150),R.uniform(-240,240),R.uniform(300,700)]); t=Tower(m); t.home(); j=lambda v=3:R.uniform(-v,v); T=[]; err=''; names={}; k=0; worst=0
    try:
        for i in range(n):
            t0=m.t
            if names and (R.random()<.45 or len(names)==29):
                b=R.choice(list(names)); t.fetch(b); o=names.pop(b); assert abs(o.z-LEVELS[1])<1 and abs(o.y-COLS[2])<8,'wrong bin came out'; w.bins.remove(o); t.done()
            else: k+=1; o=w.add(BIN_X+j(),COLS[2]+j(),j(1.5),LEVELS[1]); t.store(f'bin{k}'); names[f'bin{k}']=o
            T.append(m.t-t0)
            for b,o in names.items():
                l,c=next(p for p,v in t.at.items() if v==b); assert abs(o.z-LEVELS[l])<1,'bin on the wrong level'; worst=max(worst,math.hypot(o.x-BIN_X,o.y-COLS[c]))
        assert len(w.bins)==len(names)
    except(Trouble,AssertionError) as e: err=str(e)
    return len(T),T,worst,w.gap,getattr(w,'gapb',99),w.hit,err
def faults():
    P=[]
    def new():
        w=World(random.Random(1)); m=Sim('tower',w,[60,10,600]); t=Tower(m); t.home()
        for p in((3,0),(0,4)): t.at[p]=f'b{p[0]}'; w.add(BIN_X,COLS[p[1]],0,LEVELS[p[0]])
        return w,m,t
    def bad(n,f):
        try: f(); P.append((n,False))
        except Trouble as e: P.append((n,str(e)))
    w,m,t=new(); bad('asked for something it does not have',lambda:t.fetch('gold')); w.bins=[]; bad('bin was taken by hand',lambda:t.fetch('b3')); P.append(('and it is struck off the list','b3' not in t.at.values()))
    w,m,t=new(); bad('same name twice',lambda:t.store('b3')); [t.at.setdefault((l,c),f'{l}{c}') for l in range(6) for c in range(5) if (l,c)!=HATCH]; bad('tower full',lambda:t.store('new'))
    for n,do in(('E-stop with a bin on the tray',lambda q:setattr(q,'power',False)),('guard opened',lambda q:setattr(q,'door',False)),('lift screw jammed',lambda q:setattr(q,'jam',4))):
        w,m,t=new(); f=[0]
        def h(q):
            if not f[0] and any(b.on=='tray' and not b.half for b in w.bins) and q.pos('Z')<480: f[0]=1; do(q)
        m.hook=h; bad(n,lambda:t.fetch('b3')); z=list(m.r); m.run(1); P.append((n+': stays still afterwards',bool(f[0]) and max(abs(a-b) for a,b in zip(z,m.r))<.01))
    p=H+'/out/test.json'; os.path.exists(p) and os.remove(p); w,m,t=new(); t.path=p; t.fetch('b3'); P.append(('list survives a restart',Tower(None,p).at==t.at)); os.remove(p)
    return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; __import__('shop').build('tower')
    with ProcessPoolExecutor(6) as e: f=e.submit(faults); R=list(e.map(run,range(1,9))); F=f.result()
    T=[x for r in R for x in r[1]]; bad=[h for r in R for h in r[5]]+[r[6] for r in R if r[6]]
    print(f"{sum(r[0] for r in R)} bins stored or fetched, {sum(T)/len(T):.0f} s each, slowest {max(T):.0f} s, worst placing error {max(r[2] for r in R):.1f} mm, tightest gap: rack {min(r[3] for r in R):.1f} mm, other bins {min(r[4] for r in R):.1f} mm"); print('problems:',sorted(set(bad)) or 'none')
    for a,b in F: print('ok  ' if b else 'FAIL',a,'' if b is True else f'-> {b}')
    sys.exit(bool(bad or not all(b for _,b in F)))
