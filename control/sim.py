"""Tests the factory controller with the shelf robot's and bin lift's real control code in one pretend workshop.
python control/sim.py [workshops] [hours each]. Checks afterwards that every bin really is where the database says."""
import ctypes as C,math,os,random,shutil,subprocess,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../binlift',H+'/../common/sim']
import importlib.util as IU; _=IU.spec_from_file_location("sim_lift",H+"/../binlift/sim.py"); BL=IU.module_from_spec(_); sys.modules["sim_lift"]=BL; _.loader.exec_module(BL)      # the bin lift's own pretend world
from shop import Sim,Trouble,ROOT
from lift import Lift; from layout import *; from store import Store; from controller import Controller,Halt
P=.7; DOCK=(5,1); WAIT=(3,1); W,HH=6,4; HOMES={1:(0,3),2:(2,3),3:(1,0),4:(3,0)}
def lib():
    out=f'{ROOT}/control/out/robot.{"dll" if os.name=="nt" else "so"}'; src=[f'{ROOT}/cart/sim/lib.cpp',f'{ROOT}/cart/sim/world.h',f'{ROOT}/cart/firmware/cart_controller/cart_core.h']
    if not os.path.exists(out) or os.path.getmtime(out)<max(map(os.path.getmtime,src)): subprocess.run((['zig','c++','-w'] if shutil.which('zig') else ['g++','-fPIC'])+['-std=c++17','-O2','-shared',src[0],'-o',out],check=True)
    L=C.CDLL(out); V=C.c_void_p; L.rb_new.restype=V; L.rb_cmd.restype=C.c_char_p
    for f,a in dict(rb_new=[C.c_int]*3,rb_free=[V],rb_add=[V,C.c_int,C.c_int],rb_cmd=[V,C.c_char_p],rb_step=[V,C.c_int],rb_power=[V,C.c_int],rb_place=[V,C.c_int,C.c_float,C.c_float],rb_get=[V,C.POINTER(C.c_float)]).items(): getattr(L,f).argtypes=a
    return L
class Robot:
    def __init__(s,shop,seed): s.L=lib(); s.w=s.L.rb_new(seed,W,HH); s.shop=shop; s.b=(C.c_float*140)(); s.dead=False; s.posts()
    def posts(s): s.L.rb_place(s.w,-1,0,0); [s.L.rb_place(s.w,0,DOCK[0]*P+.416,DOCK[1]*P+y) for y in(-.30,.30)]      # the bin lift's uprights
    def ask(s,c):
        if s.dead: raise Trouble('robot does not answer')
        return s.L.rb_cmd(s.w,c.encode()).decode()
    def pause(s,t): s.L.rb_step(s.w,round(t/.005)); s.shop.later(t)
    def get(s): s.L.rb_get(s.w,s.b); return s.b
class Bench(BL.World):
    """the bin lift's world, with the shelf that the robot really parked"""
    def __init__(s,R): super().__init__(R); s.bins=[]; s.shelf=False; s.docked=None
    def new_shelf(s,*a): s.dx=s.dy=s.yaw=0
class Shop:
    def __init__(s,seed,path=':memory:',kinds=3):
        R=s.R=random.Random(seed); s.t=0.; s.r=Robot(s,seed); s.db=Store(path); s.db.now=lambda:s.t; s.lw=Bench(R); s.m=Sim('binlift',s.lw,[40,10,600]); s.loose={}; s.hook=None; s.missed=0; s.used=0; s.short=0; s.hit=[]; s.eat=True; s.next=0; s.kinds=kinds; s.gap=0
        s.items=['screws M3','bushing','bracket','gear','motor','cable']
        for i,n in enumerate(s.items): s.db.q('INSERT INTO item VALUES(?,?,?)',f'P{i}',n,8)
        for k,c in HOMES.items():
            s.r.L.rb_add(s.r.w,*c); s.db.q('INSERT INTO shelf VALUES(?,?,?)',k,'%d,%d'%c,'%d,%d'%c)
            for a in 'AB':
                pl=[f'S{k}/{a}/{l}/{c}' for l in(0,1) for c in(0,1,2)]; R.shuffle(pl)
                for p in pl[:5]: s.new(f'P{R.randrange(6)}',R.randint(30,60),p)
        for c in range(3): s.db.q('INSERT INTO slot VALUES(?,?)',c,f'P{c}' if c<kinds else None); c<kinds and s.new(f'P{c}',R.randint(5,30),f'BENCH/{c}')
        s.r.ask('LIFT DOWN'); s.r.pause(6); s.r.L.rb_step(s.r.w,10); assert s.r.ask('STATUS').split()[1]=='IDLE',s.r.ask('STATUS')
        s.r.ask('HOME 0 0 0'); s.l=Lift(s.m); s.l.home(); s.l.rest(); s.c=Controller(s.db,s.r,s.l,DOCK,WAIT); s.m.hook=s.with_lift; s.tl=s.m.t
    def new(s,item,q,place):
        s.db.q('INSERT INTO bin(item,qty,place,since) VALUES(?,?,?,?)',item,q,place,s.R.random()); b=s.db.at(place)['id']; R=s.R; j=lambda v=2:R.uniform(-v,v)
        if place[0]=='B': o=BL.Bin(BIN_X+j(),COLS[int(place[-1])]+j(),math.radians(j(1.5)),BENCH); s.lw.bins.append(o)
        else:
            k,a,l,c=place.split('/'); g=1 if a=='A' else -1; o=BL.Bin(g*(BIN_X-PARK)+j(),g*COLS[int(c)]+j(),math.radians(j(1.5)),LEVELS[int(l)]); s.loose.setdefault(int(k[1:])-1,[]).append(o)
        o.id=b
    def rot(s,i): g=s.r.get(); return g[6+3*i]*1000,g[7+3*i]*1000,g[8+3*i]
    def link(s):
        """hands bins between the shelf that is carried and the lift's world"""
        g=s.r.get(); near=None
        for i in range(int(g[5])):
            if int(g[3])!=i and abs(g[6+3*i]-DOCK[0]*P)<.05 and abs(g[7+3*i]-DOCK[1]*P)<.05: near=i
        w=s.lw
        if near is not None and w.docked is None:
            x,y,t=s.rot(near); x-=DOCK[0]*P*1000-PARK; y-=DOCK[1]*P*1000; q=round(t/(math.pi/2)); w.docked=near; w.shelf=True; w.dx,w.dy,w.yaw=x-PARK,y,t-q*math.pi/2; w.pose=(x,y,t)
            for b in s.loose.pop(near,[]): c,e=math.cos(t),math.sin(t); b.x,b.y=x+b.x*c-b.y*e,y+b.x*e+b.y*c; b.a+=t-round(t/math.pi)*math.pi; b.t0=t; w.bins.append(b)
        elif near is None and w.docked is not None:
            x,y,t=w.pose; L=[b for b in w.bins if b.z<700 and b.on=='board']; w.bins=[b for b in w.bins if b not in L]
            for b in L: c,e=math.cos(-t),math.sin(-t); u,v=b.x-x,b.y-y; b.x,b.y=u*c-v*e,u*e+v*c; b.a-=t-round(t/math.pi)*math.pi
            s.loose[w.docked]=L; w.docked=None; w.shelf=False
            if any(b.on=='tray' and b.half for b in w.bins): s.hit.append('shelf left with a bin half on the tray')
        if near is None and int(g[3])>=0:                                    # a shelf on the move near the lift: the tray must be up out of its way
            i=int(g[3])
            if math.hypot(g[6+3*i]-DOCK[0]*P,g[7+3*i]-DOCK[1]*P)<.35 and (s.m.pos('X')>2 or s.m.pos('Z')<SAFE_Z-2): s.hit.append('shelf moved while the tray was low')
    def later(s,dt):
        s.t+=dt; s.link()
        while s.eat and s.t>s.next:                                          # people and the arm use parts
            s.next=s.t+s.R.expovariate(s.kinds/135); it=f'P{s.R.randrange(s.kinds)}'; n=s.R.randint(1,3); ok=s.db.use(it,n); s.used+=n*ok; away=not s.db.one("SELECT 1 FROM bin WHERE item=? AND place LIKE 'BENCH/%'",it); s.short+=not ok and not away; s.gap+=away
        if s.hook: s.hook(s)
    def with_lift(s,m): d=m.t-s.tl; s.tl=m.t; s.r.L.rb_step(s.r.w,1); s.later(d)          # the robot is parked while the lift works
    def truth(s):
        """places where the database and the real world differ"""
        bad=[]; real={}
        for i,L in s.loose.items():
            for b in L: a='A' if b.x>0 else 'B'; g=1 if b.x>0 else -1; c=min(range(3),key=lambda c:abs(g*COLS[c]-b.y)); l=min((0,1),key=lambda l:abs(LEVELS[l]-b.z)); real[b.id]=f'S{i+1}/{a}/{l}/{c}'; e=max(abs(abs(b.x)-BIN_X+PARK),abs(b.y-g*COLS[c])); s.off=max(getattr(s,'off',0),e); e>12 and bad.append(f'bin {b.id} sits {e:.0f} mm off')
        for b in s.lw.bins:
            if b.on=='tray': real[b.id]='TRAY'
            elif b.z>700: real[b.id]=f'BENCH/{min(range(3),key=lambda c:abs(COLS[c]-b.y))}'
            else: t=s.lw.pose[2]; f=round(t/(math.pi/2))&3; real[b.id]=f"S{s.lw.docked+1}/{'A' if (f==0)==(b.x>0) else 'B'}/{int(b.z>300)}/{min(range(3),key=lambda c:abs(COLS[c]*(1 if b.x>0 else -1)-b.y))}"
        for r in s.db.q('SELECT id,place FROM bin'):
            if real.get(r['id'])!=r['place']: bad.append(f"bin {r['id']}: database {r['place']}, really {real.get(r['id'])}")
        return bad
def day(seed,hours=2.,kinds=3,learn=True):
    s=Shop(seed,kinds=kinds); s.db.learn=learn; assert s.c.start(),s.c.why
    while s.t<hours*3600 and s.c.state=='RUNNING':
        if not s.c.tick(): s.later(5)
        if s.R.random()<.03: s.new_stock()
    g=s.r.get(); J=s.db.q("SELECT state,COUNT(*) n FROM job GROUP BY state"); return dict(seed=seed,jobs={j['state']:j['n'] for j in J},why=s.c.why,bad=s.truth(),hits=s.hit+s.lw.hit+['robot touched something']*int(g[4]>0),used=s.used,short=s.short,away=s.gap,kinds=kinds,t=s.t,off=s.off,gap=min(s.lw.gap,99))
def new_stock(s):
    """a person fills an empty bin on a parked shelf and counts it"""
    for b in s.db.q("SELECT id,place FROM bin WHERE qty<9 AND place LIKE 'S%'"): s.db.count(b['id'],s.R.randint(30,60))
Shop.new_stock=new_stock
def faults(part):
    """each case: break something in the middle of a job, see that everything stops and stays still, then recover"""
    out=[]; ok=lambda n,c,w='':out.append((n,bool(c),w))
    def job(name,when,do,hours=1):
        s=Shop(7); s.eat=False; s.db.q("UPDATE bin SET qty=3 WHERE place='BENCH/1'"); assert s.c.start(),s.c.why; f=[0]
        def h(q):
            if not f[0] and when(q): f[0]=1; do(q)
        s.hook=h; s.c.tick(); s.hook=None; b=lambda:[*s.r.get()[:3],*s.m.r]; s.r.pause(2); s.m.run(1); p=b(); s.r.pause(3); s.m.run(1); still=max(abs(x-y) for x,y in zip(p,b()))<.002; return s,f[0],still
    carry=lambda q:q.r.get()[3]>=0 and q.r.get()[0]>2.0; tray=lambda q:q.l.holding and q.m.pos('Z')>400
    if part==0:
        s,f,st=job('robot',carry,lambda q:q.r.L.rb_power(q.r.w,0)); ok('robot E-stop while carrying a shelf',f and st and s.c.state=='STOPPED' and 'E-stop' in s.c.why,s.c.why); ok('refuses to start again until a person sorts it out',not s.c.start(),s.c.why)
    if part==1:
        s,f,st=job('lift',tray,lambda q:setattr(q.m,'power',False)); ok('bin lift E-stop with a bin on the tray',f and st and s.c.state=='STOPPED',s.c.why); ok('database still knows the bin is on the tray',s.db.at('TRAY') and not s.truth(),'; '.join(s.truth())); ok('refuses to start with a bin on the tray',not s.c.start(),s.c.why)
        b=s.db.at('TRAY')['id']; s.m.power=True; s.m.run(.1); s.m.do('RESET'); s.l.home(); s.l.put('bench',1); s.db.move(b,'BENCH/1'); s.l.rest(); s.r.ask('FETCH 5 1'); s.r.pause(20); k=s.db.one("SELECT id,home FROM shelf WHERE at='5,1'")
        if k: s.c.shelf_to(k['id'],tuple(map(int,k['home'].split(',')))); s.c.drive('GO 3 1')
        ok('carries on after a person puts things right',s.c.start() and not s.truth(),s.c.why+'; '.join(s.truth()))
    if part==2:
        s,f,st=job('dead',carry,lambda q:setattr(q.r,'dead',True)); ok('robot stops answering',f and s.c.state=='STOPPED',s.c.why)
    if part==3:
        s,f,st=job('stop',carry,lambda q:setattr(q.c,'ask_stop',True)); ok('Stop button while the robot carries a shelf',f and st and s.c.why=='stopped by you',s.c.why)
    if part==4:
        s,f,st=job('stop2',lambda q:q.l.holding and q.m.pos('Z')>500 and q.m.pos('Z')<700,lambda q:setattr(q.c,'ask_stop',True)); ok('Stop button while the lift holds a bin',f and st and s.c.why=='stopped by you' and not s.truth(),s.c.why)
    if part==5:
        s,f,st=job('pause',carry,lambda q:setattr(q.c,'pause_after',True)); ok('Pause finishes the job first',f and s.c.why=='paused by you' and s.db.one("SELECT state FROM job")['state']=='done' and not s.truth(),s.c.why)
    if part==6:
        def person(q): q.r.L.rb_place(q.r.w,0,q.r.get()[0]+.45*math.cos(q.r.get()[2]),q.r.get()[1]+.45*math.sin(q.r.get()[2])); q.gone=q.t+40
        s=Shop(7); s.eat=False; s.db.q("UPDATE bin SET qty=3 WHERE place='BENCH/1'"); s.c.start(); s.gone=0; seen=[0]
        def h(q):
            if not q.gone and carry(q): person(q)
            elif q.gone and q.t>q.gone and q.gone>0: q.r.posts(); q.gone=-1
            seen[0]|='WAITING' in q.r.ask('STATUS')
        s.hook=h; s.c.tick(); ok('person in the way: waits, then finishes',seen[0] and s.c.state=='RUNNING' and s.r.get()[4]==0 and not s.truth(),s.c.why)
    if part==7:
        s=Shop(7); s.eat=False; b=s.db.at('BENCH/1')['id']; s.db.q("UPDATE bin SET qty=3 WHERE id=?",b); src=s.db.source('P1',3); i=int(src['place'][1])-1; s.loose[i]=[x for x in s.loose[i] if x.id!=src['id']]; s.c.start(); s.c.tick(); ok('someone took a bin without telling it',s.c.state=='STOPPED' and 'is empty' in s.c.why,s.c.why)
    if part==8:
        s=Shop(7); s.db.q("UPDATE shelf SET at='2,2' WHERE id=2"); ok('database and robot disagree about a shelf',not s.c.start(),s.c.why)
    if part==9:
        s=Shop(7); ok('stock can never go below zero',not s.db.use('P1',9999) and not s.db.use('P1',0) and not s.db.use('P1',-5))
    if part==10:
        s=Shop(7); s.db.q("INSERT INTO job(slot,item,state) VALUES(1,'P1','running')"); c=Controller(s.db,s.r,s.l,DOCK,WAIT); ok('power cut in the middle of a job: waits for a person',c.state=='STOPPED' and 'restarted' in c.why and s.db.one('SELECT state FROM job')['state']=='failed',c.why)
    return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    n,h=(list(map(float,sys.argv[1:]))+[8,2][len(sys.argv)-1:])[:2]; lib(); BL.__dict__; __import__('shop').build('binlift')
    with ProcessPoolExecutor(12) as e: F=[e.submit(faults,k) for k in range(11)]; K=[2+(i*2>=int(n)) for i in range(int(n))]; R=list(e.map(day,range(1,int(n)+1),[h]*int(n),K)); F=[x for f in F for x in f.result()]
    done=sum(r['jobs'].get('done',0) for r in R); T=sum(r['t'] for r in R)/3600; bad=[x for r in R for x in r['bad']]; hits=[x for r in R for x in r['hits']]; why=[r['why'] for r in R if r['why']]
    print(f"{len(R)} workshops, {T:.0f} hours, {done} bins swapped, {sum(r['jobs'].get('failed',0) for r in R)} failed, {sum(r['used'] for r in R)} parts used"); [print(f"  {q}: {sum(r['t'] for r in R if r['kinds']==k)/3600:.0f} hours, ran out {sum(r['short'] for r in R if r['kinds']==k)} times, bin was away for a swap {sum(r['away'] for r in R if r['kinds']==k)} times") for k,q in((2,"one bench place kept free"),(3,"all three bench places in use"))]; print(f"bins not where the database says: {len(bad)} {bad[:3]} | collisions: {sorted(set(hits)) or 'none'} | stops: {why[:3]}"); print(f"furthest a bin sat from its place {max(r['off'] for r in R):.1f} mm, tightest gap tray to shelf {min(r['gap'] for r in R):.1f} mm")
    for a,b,w in F: print('ok  ' if b else 'FAIL',a,f'-> {w}' if w else '')
    sys.exit(bool(bad or hits or why or not all(b for _,b,_ in F)))
