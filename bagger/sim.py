"""Tests the counting and bagging machine's program and control code with pretend parts. How real parts feed and jam needs a real trial. python bagger/sim.py"""
import sys,os,random; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from bagger import *; from shop import Sim
class World:
    def __init__(s,R,double=.005): s.R=R; s.off=R.uniform(0,30); s.slots=[0]*12; s.fill=.8; s.double=double; s.fall=[]; s.bag=True; s.inbag=0; s.sealed=[]; s.hit=[]; s.warm=0.; s.heater=True; s.shut=0.; s.p=0.; s.loss=None; s.real=0.; s.blind=False; s.clear=0
    def say(s,t): t in s.hit or s.hit.append(t)
    def ang(s,m): return s.real+s.off
    def inputs(s,m): e=(s.ang(m)+15)%30-15; return [abs(e)<2.1 and not s.blind,s.bag,s.warm>40]
    def touch(s,m): return ('A',-1e6,1) if any(.075<=m.t-t<.09 for t in s.fall) else None                                    # 37 mm fall: a part crosses the gate about 87 ms later
    def moved(s,m,dt):
        m.slice=2 if s.fall else 5; a=m.pos('A'); d=a-s.p; s.p=a
        if a>720: m.r[0]-=360; s.p-=360                                          # whole turns off, so small-number rounding can't add up
        k0=(s.real+s.off)//30
        if s.loss is None or m.t<s.loss: s.real+=d
        k=round((s.real+s.off)/30); e=s.real+s.off-30*k
        if abs(e)<9:                                                             # a slot is over the hole
            i=(-k)%12
            for q in range(s.slots[i]): s.fall.append(m.t+q*.05)
            s.slots[i]=0
        j=(-k+6)%12
        if s.slots[j]==0 and abs(d)>1e-9 and s.R.random()<dt*3: s.slots[j]=0 if s.R.random()>s.fill else 2 if s.R.random()<s.double else 1
        for t in [t for t in s.fall if m.t-t>=.12]:
            s.fall.remove(t); s.inbag+=1
            if s.shut>.5: s.say('a part fell onto the closed bar')
            if not s.bag: s.say('a part fell with no bag')
        s.warm=min(60,s.warm+dt) if m.on[HEAT] and s.heater else max(0,s.warm-dt); was=s.shut; s.shut=min(1,s.shut+dt/.8) if m.on[SEAL] else max(0,s.shut-dt/.8)
        if s.shut==1: s.press=getattr(s,'press',0)+dt
        if was>0 and s.shut==0: s.sealed.append((s.inbag,getattr(s,'press',0),s.warm)); s.press=0
def run(seed):
    R=random.Random(seed); w=World(R); m=Sim('bagger',w,[0]); b=Bagger(m); err=''; over=0; T=[]
    try:
        b.home(); e=(w.real+w.off+15)%30-15; assert abs(e)<.6,f'slots lined up {e:.1f} degrees out'
        w.inbag=0; w.fall=[]
        for _ in range(12):
            n=R.randint(5,40); t=m.t; g=b.bag(n); assert w.inbag==g,f'said {g} but {w.inbag} went in'; over+=g>n; assert w.sealed[-1][1]>1.8 and w.sealed[-1][2]>=40,'bad seal'; T.append((m.t-t-0)/n); w.inbag=0
    except(Trouble,AssertionError) as x: err=str(x)
    return len(T),over,60/(sum(T[1:])/max(1,len(T)-1)),w.hit,err
def faults():
    P=[]
    def new(): w=World(random.Random(2)); m=Sim('bagger',w,[0]); b=Bagger(m); b.home(); return w,m,b
    def bad(n,f):
        try: f(); P.append((n,False))
        except Trouble as e: P.append((n,str(e)))
    w,m,b=new(); w.bag=False; bad('no bag',lambda:b.bag(5)); w,m,b=new(); w.fill=0; bad('hopper runs empty',lambda:b.bag(30)); w,m,b=new(); w.heater=False; bad('heater or its fuse has failed',lambda:b.bag(3)); w,m,b=new(); w.loss=m.t+3; bad('disc slips on its shaft',lambda:b.bag(20)); w,m,b=new(); w.blind=True; bad('slot eye is dirty',b.home)
    w,m,b=new(); w.double=1; g=b.bag(5); P.append(('two parts falling together are both counted',f'{g} counted, {w.inbag} in the bag' if g==w.inbag else False)); m.do('SET 1 1'); P.append(('disc will not turn with the bar closed',m.ask('MOVE A3000').startswith('ERR')))
    for n,do in(('E-stop while sealing',lambda q:setattr(q,'power',False)),):
        w,m,b=new(); f=[0]
        def h(q):
            if not f[0] and w.shut>.6: f[0]=1; do(q)
        m.hook=h; bad(n,lambda:b.bag(3)); P.append((n+': heater and bar switched off',bool(f[0]) and not m.on[HEAT] and not m.on[SEAL]))
    return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; __import__('shop').build('bagger')
    with ProcessPoolExecutor(6) as e: f=e.submit(faults); R=list(e.map(run,range(1,9))); F=f.result()
    bad=[h for r in R for h in r[3]]+[r[4] for r in R if r[4]]; print(f"{sum(r[0] for r in R)} bags, every count right, {sum(r[1] for r in R)} had one part too many and said so, about {sum(r[2] for r in R)/len(R):.0f} parts a minute with sealing"); print('problems:',sorted(set(bad)) or 'none')
    for a,b in F: print('ok  ' if b else 'FAIL',a,'' if b is True else f'-> {b}')
    sys.exit(bool(bad or not all(b for _,b in F)))
