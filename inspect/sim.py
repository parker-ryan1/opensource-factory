"""Tests the inspection station with drawn pictures: rounded, noisy, turned any way, unevenly lit. Real photos will be harder. python inspect/sim.py"""
import sys,os,random,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from station import *; from shop import Sim; from PIL import Image,ImageDraw,ImageFilter
K=4.                                                                           # pixels a mm
def outline(kind,bad):
    """(outline points mm, holes [(x,y,r)], height mm, grams)"""
    if kind=='gear': n=18; R=20.; P=[((R if (i//2)%2 else R-3.5)*math.cos(2*math.pi*(i+.5)/(4*n)*2 if 0 else 2*math.pi*i/(4*n)),(R if (i//2)%2 else R-3.5)*math.sin(2*math.pi*i/(4*n))) for i in range(4*n)]; Hs=[(0,0,4.)]+[(11*math.cos(a),11*math.sin(a),2.2) for a in(0,2.094,4.189)]; h,g=8.,11.
    else: P=[(-28,-14),(28,-14),(28,-2),(8,-2),(8,14),(-28,14)]; Hs=[(-20,-6,2.6),(20,-8,2.6),(-20,8,2.6),(0,6,2.6)]; h,g=5.,9.
    if bad=='missing hole': Hs=Hs[:-1]; g+=.2
    if bad=='small hole': Hs=Hs[:-1]+[(*Hs[-1][:2],Hs[-1][2]*.45)]
    if bad=='broken edge': P=[p for p in P if not(kind=='gear' and abs(math.atan2(p[1],p[0]))<.3)] if kind=='gear' else [(-28,-14),(28,-14),(28,-2),(8,-2),(8,6),(1,14),(-28,14)]
    if bad=='too small': P=[(x*.97,y*.97) for x,y in P]; Hs=[(x*.97,y*.97,r*.97) for x,y,r in Hs]
    if bad=='too short': h*=.85; g*=.85
    if bad=='light inside': g*=.8
    return P,Hs,h,g
def draw(R,kind,bad):
    P,Hs,h,g=outline(kind,bad); s=R.gauss(1,.0015); a=R.uniform(0,2*math.pi); ox,oy=R.uniform(-12,12),R.uniform(-12,12); c,q=math.cos(a),math.sin(a); S=2; W=int(124*K)
    f=lambda x,y:((62+ox+s*(x*c-y*q))*K*S,(62+oy+s*(x*q+y*c))*K*S); I=Image.new('L',(W*S,W*S),215); d=ImageDraw.Draw(I); d.polygon([f(*p) for p in P],fill=38)
    for x,y,r in Hs: u,v=f(x,y); r*=K*S*s; d.ellipse((u-r,v-r,u+r,v+r),fill=205)
    def finish(I): n=np.random.default_rng(R.randrange(1<<30)); A=np.asarray(I.resize((I.width//S,I.height//S)).filter(ImageFilter.GaussianBlur(.8)),float); y,x=np.mgrid[:A.shape[0],:A.shape[1]]; return np.clip(A*(1+R.uniform(-.12,.12)*(x/A.shape[1]-.5)+R.uniform(-.12,.12)*(y/A.shape[0]-.5))+n.normal(0,5,A.shape),0,255).astype(np.uint8)
    X=[f(*p)[0] for p in P]; J=Image.new('L',(W*S,int(40*K)*S),215); ImageDraw.Draw(J).rectangle((min(X),(30-h*s)*K*S,max(X),30*K*S),fill=38); return finish(I),finish(J),g*R.gauss(1,.008)
class World:
    def __init__(s,R): s.R=R; s.part=None; s.bins={GOOD:[],BAD:[]}; s.stuck=False; s.t=0
    def moved(s,m,dt):
        for o in(GOOD,BAD):
            if m.on[o] and s.part and not s.stuck: s.t+=dt; (s.t>.8) and (s.bins[o].append(s.part[3]),setattr(s,'part',None),setattr(s,'t',0))
class Bench(Sim):
    """adds the load cell, which the board reads outside the motion controller"""
    def ask(s,c): return f"OK {round(84210+(s.w.part[2] if s.w.part else 0)*412+s.w.R.gauss(0,60))}" if c=='WEIGH' else super().ask(c)
def new(seed):
    R=random.Random(seed); w=World(R); m=Bench('inspect',w,[0]); p=f'{H}/out/st{seed}.json'; os.path.exists(p) and os.remove(p); s=Station(m,lambda:w.part[:2] if w.part else (np.full((200,200),215,np.uint8),)*2,p); s.home(); s.zero(); w.part=(None,None,200.,'w'); s.scale(200.); w.part=None; return R,w,m,s,p
def teach(R,w,s,k,n=20):
    A=[]
    for _ in range(n): w.part=(*draw(R,k,None),'t'); A.append(s.look()); w.part=None
    s.c['kinds'][k]=learn(A)
BADS=('missing hole','small hole','broken edge','too small','too short','light inside')
def run(a):
    seed,k=a; R,w,m,s,p=new(seed); teach(R,w,s,k); T={}
    for b in(None,)*30+BADS*4: w.part=(*draw(R,k,b),b); why=s.check(k); t=T.setdefault(b,[0,0]); t[0]+=1; t[1]+=bool(why); assert not w.part and w.bins[BAD if why else GOOD][-1]==b
    os.remove(p); return k,T
def faults():
    P=[]; R,w,m,s,p=new(99)
    def bad(n,f):
        try: P.append((n,f() or False))
        except Trouble as e: P.append((n,str(e)))
    bad('asked for a kind it has not learned',lambda:s.check('cog')); bad('learning from too few parts',lambda:learn([[1]*12]*4)); teach(R,w,s,'gear'); bad('empty platform',lambda:s.check('gear')); w.part=(*draw(R,'bracket',None),'x'); bad('a different part',lambda:'rejected: '+s.check('gear')[0])
    w.part=(np.full((496,496),40,np.uint8),)*2+(11.,'x'); bad('light has failed',lambda:'rejected: '+s.check('gear')[0]); w.stuck=True; w.part=(*draw(R,'gear',None),'x'); bad('part sticks to the platform',lambda:s.check('gear')); w.stuck=False
    m.power=False; m.run(.1); bad('E-stop',lambda:s.check('gear')); P.append(('E-stop turns the sweeper signal off',not m.on[GOOD] and not m.on[BAD])); os.remove(p); return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; __import__('shop').build('inspect')
    with ProcessPoolExecutor(6) as e: f=e.submit(faults); R=list(e.map(run,[(i,k) for i in range(1,7) for k in('gear','bracket')])); F=f.result()
    T={}
    for k,t in R:
        for b,(n,r) in t.items(): q=T.setdefault(b,[0,0]); q[0]+=n; q[1]+=r
    n,r=T.pop(None); print(f'good parts: {n-r} of {n} accepted'); [print(f'{b}: {r} of {n} rejected') for b,(n,r) in T.items()]
    for a,b in F: print('ok  ' if b else 'FAIL',a,'' if b is True else f'-> {b}')
    sys.exit(bool(r is None or not all(b for _,b in F)))
