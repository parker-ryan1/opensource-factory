"""Virtual sorting cell: the real arm and belt firmware, the trained camera AI on drawn pictures, and separate geometry that judges every pick.
python sorter/sim.py run [minutes] [seed] [gap_mm]     python sorter/sim.py faults      python sorter/sim.py all"""
import sys,os,math,subprocess,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cell_layout import *; from cell import Controller; import vision as V
L1,L2,L3,ZS=215.,175.,160.,194.; DT=.02
def rot(ax,a): c,s=math.cos(a),math.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def arm_fk(q):
    """full 3D: returns wrist, tip and the tool frame (columns: along the tool, jaw opening, pad offset side). + pitch lifts the arm."""
    a=[math.radians(x) for x in q[:5]]; R=rot('z',a[0]); p=np.array([0,0,ZS])
    R=R@rot('y',-a[1]); p=p+R[:,0]*L1; R=R@rot('y',-a[2]); p=p+R[:,0]*L2; R=R@rot('y',-a[3]); w=p.copy(); R=R@rot('x',a[4]); return w,p+R[:,0]*L3,R
class Exe:
    def __init__(s,n): e=dict(os.environ); e['PATH']='C:/cygwin64/bin;'+e['PATH']; s.p=subprocess.Popen([f'{H}/out/{n}'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1,env=e); s.o=[]; s.L=[]
    def send(s,c): s.o.append(c)
    def tick(s,ms):
        for c in s.o: s.p.stdin.write(f'0 {c}\n')
        n=len(s.o)+1; s.o=[]; s.p.stdin.write(f'{ms} \n'); s.p.stdin.flush(); r=''
        for _ in range(n):
            f=s.p.stdout.readline()
            if not f: raise RuntimeError(f'firmware simulator ended, code {s.p.poll()}')
            f=f.rstrip('\n').split(';'); t=f[-1]; r=f; s.acc=getattr(s,'acc','')+t
        *l,s.acc=s.acc.split('|'); s.L+=[x.strip() for x in l if x.strip()]; return r
    def lines(s): l,s.L=s.L,[]; return l
class Part:
    n=0
    def __init__(s,r,y,kinds,x=None): Part.n+=1; s.id=Part.n; s.k=int(r.choice(4,p=kinds)); s.o,s.h=V.shape(s.k,r,r.random()<.5); s.x=BELT_X+(r.uniform(-18,18) if x is None else x); s.y=y; s.a=r.uniform(0,2*math.pi); s.where='belt'; P=np.array(s.o); s.R=np.hypot(*P.T).max()
    def world(s): c,q=math.cos(s.a),math.sin(s.a); return np.array(s.o)@np.array([[c,q],[-q,c]])+[s.x,s.y]
class World:
    def __init__(s,seed=0,gap=130.,mix=(.28,.28,.28,.16),err=2.,cont=False,frames=15.):
        s.r=np.random.default_rng(seed); s.seed=seed; s.gap,s.mix,s.err=gap,mix,err; s.arm,s.belt=Exe('arm_sim.exe'),Exe('belt_sim.exe'); s.t=0.; s.P=[]; s.next=0.; s.b=0.; s.img=None; s.imb=-99; s.held=None; s.bias=s.r.normal(0,1.,2); s.e=np.zeros(3); s.grip=0.; s.ev=[]; s.done=[]; s.tally={}; s.cam_on=True; s.cont=cont; s.frames=frames; s.minz=99; s.gapmast=999; s.low=False; s.res=None; s.tilt=0; s.new=[]; s.draw=True
        s.arm.send('_BUTTON'); s.arm.tick(60)
    def say(s,k,*a): s.tally[k]=s.tally.get(k,0)+1; s.ev.append((round(s.t,2),k)+a)
    # camera interface
    def read(s):
        if not s.cam_on: return None
        t=s.t+s.r.normal(0,.004)
        if abs(s.b-s.imb)<s.frames: return t,None
        s.imb=s.b; S=[p for p in s.P if p.where=='belt' and abs(p.y-CAM_Y)<105]
        if not S: return t,None
        if not s.draw: return t,np.zeros((160,160),'u1')
        return t,V.render([(p.k,p.x-BELT_X,p.y-CAM_Y,p.a,p.o,p.h) for p in S],np.random.default_rng(1000+s.seed))
    def tick(s):
        """advance 20 ms: motion first, then what touches what"""
        A=s.arm.tick(20); q=[float(x) for x in A[1].split()]; s.state=A[0]; b=float(s.belt.tick(20)[0]); db=b-s.b; s.b=b; s.t+=DT; s.q=q
        for p in s.P:
            if p.where=='belt': p.y+=db
        if s.b>=s.next: s.P.append(Part(s.r,-205.,s.mix)); s.next=s.b+max(60,s.gap*s.r.uniform(.6,1.4))
        w,tip,R=arm_fk(q); 
        if tip[2]>TRAVEL_Z-3 and s.low: s.low=False; s.e=np.r_[s.r.normal(0,s.err,2)+s.bias,s.r.normal(0,1.)]
        elif not s.low and tip[2]<TRAVEL_Z-6: s.low=True
        pad=tip+s.e+R[:,2]*PAD_OFF; f=tip[2]+s.e[2]-TIP; jaw=R[:2,1]; lat=R[:2,2]; over=abs(tip[0]-BELT_X)<110 and abs(tip[1])<270; out=q[1]<110
        s.gapmast=min(s.gapmast,min(w[1]-49,tip[1]-45)-(CAM_Y+25)) if out and w[0]>150 else s.gapmast
        if over and out: 
            s.minz=min(s.minz,f-BELT_TOP)
            if f<BELT_TOP: s.once('finger touches belt')
        # a finger is a 10 x 40 mm pad, inner face at the grip opening
        if f<BELT_TOP+PART_H and over and s.held is None and out:
            if abs(db)>.05: s.once('belt moved with fingers down')
            s.tilt=max(s.tilt,math.degrees(math.acos(min(1,-R[2,0]))))
            for p in s.P:
                if p.where!='belt' or math.hypot(p.x-pad[0],p.y-pad[1])>90: continue
                W=p.world()-pad[:2]; u,l=W@jaw,W@lat; hit=[]
                n=len(W); D=np.concatenate([W+(np.roll(W,-1,0)-W)*k/5 for k in range(5)]); u,l=D@jaw,D@lat; g=q[5]+.5
                if ((abs(u)>g)&(abs(u)<g+10)&(abs(l)<20)).any():
                    if q[5]<s.grip-1e-6 or abs(u[abs(l)<20]).max()<=g+1.5: s.touch(p,u,l,jaw,pad)       # closing on it
                    else: s.once(f'finger hits a part',p.id)
        elif f>BELT_TOP+PART_H+5: s.flag=set()
        if s.held is not None:
            p=s.held; p.x,p.y=pad[0]+s.off@np.array([jaw[0],lat[0]]),pad[1]+s.off@np.array([jaw[1],lat[1]])
            if q[5]>s.gclose+1.: s.release(p,f)
        s.grip=q[5]
        for p in s.P:
            if p.where=='belt' and p.y>251: p.where='end bin'; s.finish(p)
        s.P=[p for p in s.P if p.where=='belt' or p is s.held]
    flag=set()
    def once(s,k,*a):
        if (k,)+a not in s.flag: s.flag=s.flag|{(k,)+a}; s.say(k,*a)
    def touch(s,p,u,l,jaw,pad):
        """closing fingers push the part to the middle; it is held when both fingers bear on it"""
        c=(u.max()+u.min())/2; W=p.world()-pad[:2]; inl=abs(l)<20; wide=u[inl].max()-u[inl].min(); p.x-=jaw[0]*c; p.y-=jaw[1]*c
        if 2*s.q[5]+1<=wide+.3 and s.held is None:
            m=np.array([p.x-pad[0],p.y-pad[1]]); la=abs(m@np.array([-jaw[1],jaw[0]]))
            mis=abs((math.degrees(p.a)+90-math.degrees(math.atan2(jaw[1],jaw[0]))+90)%180-90) if p.k==1 else 0
            if la>14 or mis>20: s.once('bad grip',p.id,round(la,1),round(mis)); return
            s.held=p; p.where='hand'; s.gclose=s.q[5]; s.off=np.array([0,m@np.array(arm_fk(s.q)[2][:2,2])]); s.say('picked',p.id)
    def release(s,p,f):
        s.held=None; best=None
        for k in range(3):
            x,y=bin_xy(k); a=math.radians(BIN_AZ[k]); d=np.array([p.x-x,p.y-y]); r,t=abs(d@[math.cos(a),math.sin(a)]),abs(d@[-math.sin(a),math.cos(a)])
            if r<BIN[0]/2-2.4 and t<BIN[1]/2-2.4: best=(k,min(BIN[0]/2-2.4-r,BIN[1]/2-2.4-t)-p.R)
        p.where=f'bin {best[0]+1}' if best else 'floor'; s.binroom=min(getattr(s,'binroom',99),best[1]) if best else -99; s.finish(p)
    def finish(s,p):
        good=p.k<3; w=p.where; s.done.append(p)
        s.say('sorted right' if good and w==f'bin {p.k+1}' else 'reject to end bin' if not good and w=='end bin' else 'good part to end bin' if good and w=='end bin' else 'REJECT IN A GOOD BIN' if not good and w.startswith('bin') else 'dropped' if w=='floor' else 'WRONG BIN',p.id,CLASSES[p.k],w)
def make(seed,gap,eye=None,**k):
    import torch; torch.set_num_threads(1); w=World(seed,gap,**k); log=[]; c=Controller(w.arm,w.belt,w,eye or V.Eye('cpu'),log); return w,c,log
def run(minutes=30.,seed=0,gap=130.,**k):
    w,c,log=make(seed,gap,**k); 
    while w.t<minutes*60: c.step(w.t); w.tick()
    n=w.tally; R=dict(seed=seed,gap=gap,minutes=minutes,halted=c.mode=='HALT',tally=n,sorted_per_hour=round(n.get('sorted right',0)/minutes*60,1),parts_per_hour=round(len(w.done)/minutes*60,1),finger_gap_to_belt=round(w.minz,1),gap_to_camera_arm=round(w.gapmast),tool_tilt=round(w.tilt,2),room_in_bin=round(getattr(w,'binroom',0),1),too_close=c.count['too close']); R['log']=log; R['ev']=w.ev; return R
def faults():
    """each case: break something, and check the cell stops or copes"""
    out=[]
    def case(name,act,ok,when=25.,after=8.,**k):
        w,c,log=make(3,130.,**k); w.pre=None
        while w.t<when: c.step(w.t); w.tick()
        w.b0=None; act(w)
        while w.t<when+after:
            c.step(w.t); w.tick()
            if w.t>when+4 and w.b0 is None: w.b0=w.b; w.q0=list(w.q)
        r=bool(ok(w,c)); out.append(r); print('PASS' if r else 'FAIL',name,'|',c.mode,[x for x in log if 'HALT' in x[1]][-1:],flush=True)
    still=lambda w:abs(w.b-w.b0)<.5 and max(abs(a-b) for a,b in zip(w.q,w.q0))<.5
    case('nothing broken: keeps running',lambda w:0,lambda w,c:c.mode=='RUN',after=20.)
    def es(w): w.arm.send('_ESTOP1'); w.belt.send('_POWER0')
    case('E-stop pressed: arm and belt stop, cell halts',es,lambda w,c:c.mode=='HALT' and still(w) and w.state=='ESTOP')
    case('belt jams: motor off, cell halts',lambda w:w.belt.send('_JAM'),lambda w,c:c.mode=='HALT' and still(w),after=40.)
    case('encoder unplugged: belt stops, cell halts',lambda w:w.belt.send('_ENC0'),lambda w,c:c.mode=='HALT' and still(w))
    case('camera dies: cell halts',lambda w:setattr(w,'cam_on',False),lambda w,c:c.mode=='HALT' and still(w))
    def dead(w): w.arm.lines=lambda:[]
    case('arm USB unplugged: belt stops, cell halts',dead,lambda w,c:c.mode=='HALT' and abs(w.b-w.b0)<.5,after=9.)
    def pc(w): w.arm.send=w.belt.send=lambda c:0
    case('PC crashes while the belt runs: belt stops itself',pc,lambda w,c:abs(w.b-w.b0)<.5,when=4.,after=8.)
    return all(out)
def _r(a): return run(*a[0],**a[1])
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else 'run'
    if m=='run':
        r=run(*[float(x) if i!=1 else int(x) for i,x in enumerate(sys.argv[2:])]); print(json.dumps({k:v for k,v in r.items() if k not in('log','ev')},indent=1)); print(*r['log'][:40],sep='\n'); print(*[e for e in r['ev'] if e[1] not in('picked','sorted right','reject to end bin')][:30],sep='\n')
    elif m=='faults': sys.exit(not faults())
    elif m=='all':
        from multiprocessing import Pool
        J=[((10.,s,130.),{}) for s in range(10,16)]+[((10.,20,70.),{}),((10.,21,70.),{}),((10.,22,130.),dict(err=4.)),((10.,23,130.),dict(err=4.)),((10.,24,130.),dict(mix=(.1,.1,.1,.7))),((10.,25,130.),dict(mix=(.1,.1,.1,.7)))]
        N=['normal']*6+['crowded belt']*2+['arm twice as sloppy']*2+['mostly rejects']*2
        with Pool(6) as p: R=p.map(_r,J,1)
        for n,r in zip(N,R): r['case']=n; print(n,r['seed'],r['tally'],'halted' if r['halted'] else '','gap belt',r['finger_gap_to_belt'],'camera',r['gap_to_camera_arm'],'bin',r['room_in_bin'],'too close',r['too_close'],flush=True); [print('    ',e) for e in r['ev'] if e[1] not in('picked','sorted right','reject to end bin')][:0]
        for r in R:
            for e in r['ev']:
                if e[1] not in('picked','sorted right','reject to end bin'): print('  ',r['case'],r['seed'],e,[x for x in r['log'] if len(e)>2 and x[1].startswith(f'part {e[2]} ')][:1])
        json.dump(R,open(H+'/out/cell_results.json','w'))
