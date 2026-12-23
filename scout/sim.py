"""Tests the stock count: the shelf robot's real drive code carries the mast round a pretend shop, and drawn pictures stand in for the cameras. python scout/sim.py"""
import sys,os,math,random; os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')          # one maths thread per worker, set before numpy loads
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../control',H+'/../binlift',H+'/../common/sim']
import importlib.util as IU,numpy as np; from PIL import Image,ImageDraw,ImageFilter
from scan import *; import labels
_=IU.spec_from_file_location('ctl_sim',H+'/../control/sim.py'); CS=IU.module_from_spec(_); sys.modules['ctl_sim']=CS; _.loader.exec_module(CS)
P=.7
def picture(R,bins,off,turn,W=1280,H_=960,rough=1.):
    """bins: [(u mm to the right, height of the bin's floor, number)] on the wall of bins in front. off: camera sideways error mm. turn: robot's angle error"""
    D=DIST+R.uniform(-10,10); f=W/FOV; I=Image.new('L',(W,H_),R.randint(60,110)); d=ImageDraw.Draw(I); q=lambda u,z:((lambda x,y:(W/2+f*(x*math.cos(turn)-D*math.sin(turn))/(D*math.cos(turn)+x*math.sin(turn)),H_/2-f*y/(D*math.cos(turn)+x*math.sin(turn))))(u-off,z-CAM_Z))
    for z in LEVELS: a,b=q(-240,z),q(240,z-20); d.rectangle((a[0],a[1],b[0],b[1]),fill=170)
    for u,z,n in bins:
        a,b=q(u-52,z+50),q(u+52,z); d.rectangle((*a,*b),fill=R.randint(90,200))
        if n is None: continue
        L=labels.draw(n,24); s=22.5; t=math.radians(R.gauss(0,3)); C=[q(u+x*math.cos(t)-y*math.sin(t),z+25+x*math.sin(t)+y*math.cos(t)) for x,y in((-s,s),(s,s),(s,-s),(-s,-s))]
        M=np.linalg.inv(labels.warp(C)); M/=M[2,2]; w=L.width; S=np.diag([w,w,1.])@M; S/=S[2,2]; T=L.transform((W,H_),Image.PERSPECTIVE,S.ravel()[:8],Image.BILINEAR,fillcolor=0); K=Image.new('L',L.size,255).transform((W,H_),Image.PERSPECTIVE,S.ravel()[:8],Image.BILINEAR,fillcolor=0); I.paste(T,(0,0),K)
    a=np.asarray(I.filter(ImageFilter.GaussianBlur(R.uniform(.6,1.4)*rough)),float); y,x=np.mgrid[:H_,:W]; a=a*(R.uniform(.55,1.05)+R.uniform(-.25,.25)*(x/W-.5)+R.uniform(-.25,.25)*(y/H_-.5))+np.random.default_rng(R.randrange(1<<30)).normal(0,6*rough,a.shape); return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
class Bot:
    def __init__(s,shop): s.s=shop
    def heading(s): return int(s.s.r.ask('STATUS').split()[4])
    def map(s): return s.s.c.cells()
    def go(s,x,y): s.s.c.drive(f'GO {x} {y}')
def count(seed):
    R=random.Random(seed); s=CS.Shop(seed); s.eat=False; real={b['place']:b['id'] for b in s.db.q("SELECT id,place FROM bin WHERE place LIKE 'S%'")}
    for k in R.sample(range(1,5),2):                                               # some shelves have been turned round since
        x,y=CS.HOMES[k]; s.r.L.rb_step(s.r.w,1); s.r.ask(f'SHELF {x} {y} 1 2')
    turned={c:f for c,f in s.c.cells().items()}; s.r.L.rb_add(s.r.w,5,2); s.r.ask('SHELF 5 2 1'); s.c.check=lambda:None; C=s.c
    def drive(c):
        r=s.r.ask(c); assert r=='OK',f'{c}: {r}'
        for _ in range(4000):
            s.r.L.rb_step(s.r.w,50); q=C.status()
            if q['mode']!='RUN': break
        assert q['mode']=='IDLE',q['note']; assert (q['x'],q['y'])==tuple(map(int,c.split()[1:3])),f'{c} ended at {q}'
    C.drive=drive; drive('FETCH 5 2'); want=[]; L=list(real); byb={v:p for p,v in real.items()}
    a,b=R.sample(L,2); real[a],real[b]=real[b],real[a]; g=R.choice([p for p in L if p not in(a,b)]); gone=real.pop(g); e=R.choice([p for k in range(1,5) for p in s.db.spots(k) if p not in real and p!=g and not s.db.at(p)]); real[e]=900+seed
    want={('moved',real[a],a),('moved',real[b],b),('gone',gone,g),('new',900+seed,e)}
    def shoot(cam):
        s.r.L.rb_step(s.r.w,200); v=s.r.get(); x,y,t=v[0],v[1],v[2]; look=t+(math.pi/2 if cam=='left' else -math.pi/2); q=round(look/(math.pi/2))%4; cx,cy=round(x/P),round(y/P); cell=(cx+(1,0,-1,0)[q],cy+(0,1,0,-1)[q]); k=next(k for k,c in CS.HOMES.items() if c==cell)
        side='AB'[(( (q+2)%4-turned[cell])%4)//2]; ax=look-math.pi/2; off=((x-cx*P)*math.cos(ax)+(y-cy*P)*math.sin(ax))*1000; turn=look-q*math.pi/2; turn=(turn+math.pi)%(2*math.pi)-math.pi; J=lambda:R.uniform(-4,4)
        return picture(R,[(COLS[int(p[-1])]+J(),LEVELS[int(p.split('/')[2])],n) for p,n in real.items() if p.startswith(f'S{k}/{side}/')],off,-turn)
    miss=[]; T=tour(Bot(s),s.db,shoot,log=miss.append); seen,bad=report(s.db,T); done={f'S{k}/{q}/' for k,q in T}; truth={p:n for p,n in real.items() if p[:5]in done}; g=s.r.get()
    exp=sum(1 for w in want if w[2][:5] in done or(w[0]=='moved' and byb[w[1]][:5] in done and False)); return len(truth),sum(seen.get(p)==n for p,n in truth.items()),sum(truth.get(p)!=n for p,n in seen.items()),len(T),miss,sum(any(str(w[1]) in b.split() and w[2] in b for b in bad) for w in want if w[2][:5] in done),exp,int(g[4]),bad
def read_only(a):
    seed,rough,tilt=a; R=random.Random(seed); ok=n=wrong=0
    for _ in range(12):
        B=[(c+R.uniform(-4,4),z,R.randrange(65536)) for z in LEVELS for c in COLS]; S={(LEVELS.index(z),min(range(3),key=lambda i:abs(COLS[i]-u))):v for u,z,v in B}; G=read(picture(R,B,R.uniform(-12,12),math.radians(R.uniform(-tilt,tilt)),rough=rough),1,'A'); G={tuple(map(int,p.split('/')[2:])):v for p,v in G.items()}
        n+=6; ok+=sum(G.get(k)==v for k,v in S.items()); wrong+=sum(S.get(k)!=v for k,v in G.items())
    return rough,n,ok,wrong
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; CS.lib(); __import__('shop').build('binlift')
    with ProcessPoolExecutor(6) as e: f=[e.submit(count,i) for i in range(1,9)]; Q=list(e.map(read_only,[(i,r,3) for r in(1.,2.,3.) for i in range(1,5)])); C=[x.result() for x in f]
    for r in(1.,2.,3.): q=[x for x in Q if x[0]==r]; print(f"labels, {'normal' if r==1 else f'{r:.0f} times the blur and noise'}: {sum(x[2] for x in q)} of {sum(x[1] for x in q)} read, {sum(x[3] for x in q)} read wrongly")
    print(f"{len(C)} counts: {sum(c[3] for c in C)} shelf sides photographed, {sum(c[1] for c in C)} of {sum(c[0] for c in C)} bins found in the right place, {sum(c[2] for c in C)} wrong, {sum(c[5] for c in C)} of {sum(c[6] for c in C)} planted mistakes reported, robot touched something {sum(c[7] for c in C)} times"); print('example:',C[0][4],*C[0][8],sep='\n  ')
    sys.exit(bool(sum(c[2]+c[7] for c in C) or sum(c[5] for c in C)!=sum(c[6] for c in C) or any(x[3] for x in Q)))
