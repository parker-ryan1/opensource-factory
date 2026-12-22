"""Discrete-event simulation of the drone factory. python factory/sim.py  -> prints the sweep, writes factory/results.json + trace.json
Printers run day and night but people (plate swaps, soldering, tests) only work the shift. Times marked [EST] in ASSUME are estimates."""
import heapq,random,json,statistics as st,os,sys
H=os.path.dirname(os.path.abspath(__file__)); CY={k:json.load(open(f'{H}/cell_{k}.json'))['cycle']/60 for k in('R1','R2','R3')}
V={k:v['vol_cm3'] for k,v in json.load(open(H+'/print_parts.json')).items()}
ASSUME=dict(flow_mm3_s=7.0,shift_h=8,plate_swap_min=6,print_fail=.05,       # [EST] average flow incl. travel and cooling
 prep_min=20,plug_min=9,bench_min=14,fly_min=14,                            # [EST] solder + inserts + wires in tubes / plug + GPS, radio, camera / configure, calibrate, spin test without props / props, flight test, pack
 robot_fault=.03,fault_min=4,bench_fail=.06,rework_min=20,index_min=.4,maint_cycle_factor=1.15)
A=ASSUME; pl=lambda items:sum(V[p]*n*f for p,n,f in items)*1000/A['flow_mm3_s']/60    # minutes
PLATE={'shell':(2,pl([('Q01',2,.62),('Q02',2,.62),('Q04',2,.85),('Q05',2,.85)])),'pods':(2,pl([('Q03',8,.75)]))}   # drones' worth per plate, minutes
class Sim:
    def __init__(s): s.t=0.; s.q=[]; s.n=0
    def at(s,t,f,*a): s.n+=1; heapq.heappush(s.q,(t,s.n,f,a))
    def go(s,g): s.step(g,None)
    def step(s,g,v):
        try: c=g.send(v)
        except StopIteration: return
        if isinstance(c,(int,float)): s.at(s.t+c,s.step,g,None)
        else: c.wait(g)
    def run(s,T):
        while s.q and s.q[0][0]<=T: s.t,_,f,a=heapq.heappop(s.q); f(*a)
        s.t=T
class Res:
    """people only start a task inside the shift"""
    def __init__(s,S,n,name,shift=False): s.S,s.free,s.n,s.name,s.shift=S,n,n,name,shift; s.w=[]; s.busy=0.; s.pend=False
    def wait(s,g,pr=5): pass
    def req(s,pr=5): return Req(s,pr)
    def kick(s):
        if s.shift and s.S.t%1440>=A['shift_h']*60:
            if not s.pend: s.pend=True; s.S.at((s.S.t//1440+1)*1440,s.wake)
            return
        while s.free and s.w: s.free-=1; _,_,g=heapq.heappop(s.w); s.S.at(s.S.t,s.S.step,g,None)
    def wake(s): s.pend=False; s.kick()
    def rel(s,dt): s.free+=1; s.busy+=dt; s.kick()
class Req:
    def __init__(s,r,pr): s.r,s.pr=r,pr
    def wait(s,g): s.r.S.n+=1; heapq.heappush(s.r.w,(s.pr,s.r.S.n,g)); s.r.kick()
class Store:
    def __init__(s,S): s.S=S; s.n=0; s.w=[]
    def put(s,k=1): s.n+=k; s.kick()
    def kick(s):
        while s.w and s.n>=s.w[0][0]: k,g=s.w.pop(0); s.n-=k; s.S.at(s.S.t,s.S.step,g,None)
    def get(s,k=1): return Get(s,k)
class Get:
    def __init__(s,st_,k): s.s,s.k=st_,k
    def wait(s,g): s.s.w.append((s.k,g)); s.s.kick()
def factory(np_,nw,days=20,seed=0,robots=True,trace=None):
    R=random.Random(seed); S=Sim(); W=Res(S,nw,'people',True); r1,r2,r3=[Res(S,1,x) for x in('R1','R2','R3')]; bench=Res(S,2,'bench'); pal=Res(S,4,'pallets')
    sh,po,prep,done=Store(S),Store(S),Store(S),[]; pb=[0.]; made=dict(shell=0,pods=0); wip=[0]
    j=lambda m,s=.15:max(.3*m,R.gauss(m,m*s))
    def log(*a):
        if trace is not None: trace.append((round(S.t,2),)+a)
    def person(pr,m):
        yield W.req(pr); d=j(m); yield d; W.rel(d)
    def printer(i):
        while True:
            k='shell' if made['shell']*PLATE['pods'][1]*0+made['shell']<=made['pods'] else 'pods'; made[k]+=PLATE[k][0]
            yield from person(0,A['plate_swap_min']); d=j(PLATE[k][1],.04); log('print',i,k,round(d)); yield d; pb[0]+=d; log('printed',i,k)
            if R.random()<A['print_fail']: made[k]-=PLATE[k][0]; continue
            (sh if k=='shell' else po).put(PLATE[k][0])
    def robot(res,k,u,manual):
        if robots:
            yield res.req(); d=CY[k]*A['maint_cycle_factor']; log('start',k,u); yield d
            if R.random()<A['robot_fault']*3: yield from person(1,A['fault_min']); d+=A['fault_min']
            res.rel(d); log('end',k,u)
        else: yield from person(4,manual)
    def unit(u):
        yield po.get(); yield sh.get(); wip[0]+=1
        yield from robot(r1,'R1',u,9); yield from person(3,A['prep_min'])
        yield pal.req(); t0=S.t; log('pallet',u); yield from robot(r2,'R2',u,6); yield A['index_min']; log('at','plug',u); yield from person(2,A['plug_min']); log('plugged',u); yield A['index_min']; yield from robot(r3,'R3',u,7); pal.rel(S.t-t0); log('off',u)
        yield bench.req(); t0=S.t; yield from person(2,A['bench_min']); bench.rel(S.t-t0)
        if R.random()<A['bench_fail']: yield from person(2,A['rework_min'])
        yield from person(2,A['fly_min']); done.append(S.t); wip[0]-=1; log('done',u)
    for i in range(np_): S.go(printer(i))
    for u in range(3000): S.at(0,lambda u=u:S.go(unit(u))) if u<1500 else None
    T=days*1440; S.run(T); warm=5; n=sum(d>warm*1440 for d in done)/(days-warm); m=A['shift_h']*60*days
    return dict(per_day=n,people=W.busy/(nw*m),printers=pb[0]/(np_*T),R1=r1.busy/T,R2=r2.busy/T,R3=r3.busy/T,R1_shift=r1.busy/m,wip=wip[0],stock_shell=sh.n,stock_pods=po.n)
if __name__=='__main__':
    print('robot cycles (min)',{k:round(v,1) for k,v in CY.items()}); print('plates (min)',{k:round(v[1]) for k,v in PLATE.items()}, 'printer hours per drone',round(sum(v[1]/v[0] for v in PLATE.values())/60,1))
    human=lambda rb:A['prep_min']+A['plug_min']+A['bench_min']+A['fly_min']+A['bench_fail']*A['rework_min']+2*A['plate_swap_min']/2*1.05+(0 if rb else 22); print('people minutes per drone: with robots',round(human(1),1),' by hand',round(human(0),1))
    out=[]; print(' printers people robots | drones/day (10 seeds)  people  printers  R1')
    for np_,nw,rb in((2,1,1),(3,1,1),(4,1,1),(6,1,1),(4,2,1),(6,2,1),(8,2,1),(8,3,1),(10,3,1),(12,4,1),(3,1,0),(4,1,0),(6,2,0),(8,3,0)):
        x=[factory(np_,nw,seed=s,robots=bool(rb)) for s in range(10)]; m={k:st.mean(y[k] for y in x) for k in x[0]}; sd=st.stdev(y['per_day'] for y in x)
        out.append(dict(printers=np_,people=nw,robots=rb,sd=sd,**{'use_'+k if k in('people','printers') else k:v for k,v in m.items()})); print(f"   {np_:3}     {nw}     {'yes' if rb else 'no ':3}  | {m['per_day']:5.1f} +/- {sd:.1f}        {m['people']*100:3.0f}%   {m['printers']*100:3.0f}%    {m['R1_shift']*100:3.0f}%",flush=True)
    tr=[]; factory(6,2,days=6,seed=3,trace=tr); json.dump(dict(assume=A,sweep=out,cycles=CY,plates=PLATE),open(H+'/results.json','w'),indent=1); json.dump(tr,open(H+'/trace.json','w')); print(len(tr),'trace events')
