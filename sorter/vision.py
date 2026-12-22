"""Camera AI for the sorting cell: made-up training pictures, a small neural net, training and exam.
python sorter/vision.py train | test        Picture: 160x160 grey, 1 mm per pixel, centred under the camera."""
import sys,os,math,time,json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cell_layout import *
N=160; SS=3; CLS=len(CLASSES); circ=lambda r,n=40:[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)) for i in range(n)]
def star(n,a,b): return [((a if i%2==0 else b)*math.cos(math.pi*i/n),(a if i%2==0 else b)*math.sin(math.pi*i/n)) for i in range(2*n)]
def shape(k,r,unseen=False):
    """outline, holes. k is the class; rejects are drawn from many families, and `unseen` families are never used in training"""
    if k==0: return gear_outline(),[circ(4)]
    if k==1: return BRACKET,[]
    if k==2: return circ(18),[circ(9)]
    if unseen:
        f=r.integers(5)
        if f==0: return [(-21,-6),(-6,-6),(-6,-21),(6,-21),(6,-6),(21,-6),(21,6),(6,6),(6,21),(-6,21),(-6,6),(-21,6)],[]
        if f==1: return star(5,23,11),[]
        if f==2: return [(-22,-16),(22,-16),(22,-6),(6,-6),(6,18),(-6,18),(-6,-6),(-22,-6)],[]
        if f==3: return [(20*math.cos(a),20*math.sin(a)) for a in np.linspace(-2.2,2.2,30)]+[(12*math.cos(a)-3,12*math.sin(a)) for a in np.linspace(2.0,-2.0,30)],[]
        return circ(20,3),[circ(5)]
    f=r.integers(9)
    if f<=1: a=r.integers(20); return gear_outline(miss={int(a+i)%20 for i in range(r.integers(3,8))}),[circ(4)]          # broken gear
    if f==2: g=r.uniform(.5,1.2); return [(18*math.cos(a),18*math.sin(a)) for a in np.linspace(g,2*math.pi-g,34)]+[(9*math.cos(a),9*math.sin(a)) for a in np.linspace(2*math.pi-g,g,34)],[]   # cracked ring
    if f==3: q=r.choice([r.uniform(9,14.5),r.uniform(22.5,27)]); return circ(q),[circ(q*r.uniform(.3,.6))]                  # wrong size ring
    if f==4: c=r.uniform(6,17); return [(-25,-15),(25,-15),(25,-7+max(0,22-c-6)),(17,-7+max(0,22-c-6)),(17,-7),(-17,-7),(-17,15),(-25,15)],[]   # snapped bracket leg
    if f==5: a,b=r.uniform(14,28),r.uniform(5,14); return [(-a,-b),(a,-b),(a,b),(-a,b)],[]
    if f==6: return circ(r.uniform(12,24),6),[circ(r.uniform(4,8))]
    if f==7: a,b,c=r.uniform(16,26),r.uniform(12,22),r.uniform(6,10); return [(-a,-b),(a,-b),(a,-b+c),(-a+c,-b+c),(-a+c,b),(-a,b)],[]
    m=r.integers(4,9); return [(q*math.cos(t),q*math.sin(t)) for t,q in zip(np.sort(r.uniform(0,2*math.pi,m)),r.uniform(12,26,m))],[]
def render(parts,r,hard=0.):
    """parts: (class, x, y, angle, outline, holes) in mm from the picture centre. Height parallax, shadow, light, blur, dirt, noise."""
    S=N*SS; belt=r.uniform(.10,.42); im=Image.new('F',(S,S),belt*255); d=ImageDraw.Draw(im); P=lambda p:[((x+N/2)*SS,(y+N/2)*SS) for x,y in p]
    for _ in range(r.integers(0,4)): y=r.uniform(-90,90); d.line(P([(-90,y),(90,y+r.uniform(-4,4))]),fill=float(255*np.clip(belt+r.uniform(-.06,.06),0,1)),width=int(r.integers(1,5)))
    for _ in range(r.integers(0,14)): x,y,q=r.uniform(-80,80),r.uniform(-80,80),r.uniform(.4,1.6); d.ellipse(P([(x-q,y-q),(x+q,y+q)])[0]+P([(x-q,y-q),(x+q,y+q)])[1],fill=float(255*np.clip(belt+r.uniform(-.1,.2),0,1)))
    sh=Image.new('L',(S,S),0); sd=ImageDraw.Draw(sh); la,ll=r.uniform(0,2*math.pi),r.uniform(0,9+4*hard); T=[]
    for k,x,y,a,o,h in parts:
        c,s=math.cos(a),math.sin(a); w=lambda p,z=0.,x=x,y=y,c=c,s=s:[((x+c*u-s*v)*(1+z/(CAM_Z-BELT_TOP-z)),(y+s*u+c*v)*(1+z/(CAM_Z-BELT_TOP-z))) for u,v in p]; T.append((w,o,h))
        sd.polygon(P([(u+ll*math.cos(la),v+ll*math.sin(la)) for u,v in w(o)]),fill=255)
    sh=np.asarray(sh.filter(ImageFilter.GaussianBlur(SS*r.uniform(1,4))),float)/255; im=Image.fromarray((np.asarray(im)*(1-r.uniform(.2,.6)*sh)).astype('f4')); d=ImageDraw.Draw(im)
    for w,o,h in T:
        t=r.uniform(.45,.98); t=max(t,belt+.16) if r.random()<.85 else max(.02,belt-r.uniform(.1,.2)); side=t*r.uniform(.5,.85)
        for z in np.linspace(0,PART_H,7): d.polygon(P(w(o,z)),fill=float(255*(t if z==PART_H else side)))
        for q in h: d.polygon(P(w(q,PART_H)),fill=float(255*belt*.6)); 
    a=np.asarray(im,'f4').reshape(N,SS,N,SS).mean((1,3))
    a=np.asarray(Image.fromarray(np.clip(a,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(r.uniform(.2,.8+.5*hard))),'f4'); g=np.linspace(-1,1,N); a=a*(1+r.uniform(-.25,.25)*(1+hard)*g[None]+r.uniform(-.25,.25)*(1+hard)*g[:,None])*r.uniform(.75,1.25)+r.normal(0,r.uniform(1,7+5*hard),(N,N))
    return np.clip(a,0,255).astype('u1')
def scene(r,unseen=False,hard=0.,n=None):
    out=[]
    for _ in range((int(r.integers(0,5)) if n is None else n)*3):
        if len(out)>=4: break
        k=int(r.choice(4,p=[.23,.23,.18,.36])); x,y=r.uniform(-40,40),r.uniform(-92,92)
        if all(math.hypot(x-p[1],y-p[2])>r.uniform(46,60) for p in out): out.append((k,x,y,r.uniform(0,2*math.pi),*shape(k,r,unseen)))
    return out,render(out,r,hard)
def job(a): seed,n,u,h=a; r=np.random.default_rng(seed); return [scene(r,u,h) for _ in range(n)]
def data(n,seed,unseen=False,hard=0.):
    from multiprocessing import Pool
    with Pool(10) as p: L=sum(p.map(job,[(seed+i,n//40,unseen,hard) for i in range(40)]),[])
    return [[p[:4] for p in s] for s,_ in L],np.stack([i for _,i in L])
def net():
    import torch.nn as nn; C=lambda a,b,s=1,d=1:nn.Sequential(nn.Conv2d(a,b,3,s,d,d,bias=False),nn.BatchNorm2d(b),nn.ReLU())
    return nn.Sequential(C(1,24,2),C(24,32),C(32,48,2),*[C(48,48,1,d) for d in(1,2,4,8,2,1)],nn.Conv2d(48,CLS+4,1))      # class maps, offset x y, cos2a sin2a
def targets(lab):
    G=N//4; n=len(lab); hm=np.zeros((n,CLS,G,G),'f4'); reg=np.zeros((n,4,G,G),'f4'); m=np.zeros((n,2,G,G),'f4'); yy,xx=np.mgrid[:G,:G]
    for i,s in enumerate(lab):
        for k,x,y,a in s:
            gx,gy=(x+N/2)/4,(y+N/2)/4; cx,cy=int(gx),int(gy)
            if not(0<=cx<G and 0<=cy<G): continue
            hm[i,k]=np.maximum(hm[i,k],np.exp(-((xx-cx)**2+(yy-cy)**2)/2.5)); 
            for u in(-1,0,1):
                for v in(-1,0,1):
                    if 0<=cx+u<G and 0<=cy+v<G: reg[i,:2,cy+v,cx+u]=gx-(cx+u),gy-(cy+v); reg[i,2:,cy+v,cx+u]=math.cos(2*a),math.sin(2*a); m[i,0,cy+v,cx+u]=1; m[i,1,cy+v,cx+u]=k==1
    return hm,reg,m
def decode(o,thr=.35):
    """net output (numpy, one picture) -> list of dicts x y (mm from centre), class probabilities, angle"""
    p=1/(1+np.exp(-o[:CLS])); s=p.max(0); G=s.shape[0]; q=np.pad(s,2); loc=np.max([q[2+i:2+i+G,2+j:2+j+G] for i in range(-2,3) for j in range(-2,3)],0); out=[]
    for y,x in zip(*np.where((s>=loc)&(s>thr))):
        a=dict(x=float((x+o[CLS,y,x])*4-N/2),y=float((y+o[CLS+1,y,x])*4-N/2),p=p[:,max(0,y-1):y+2,max(0,x-1):x+2].max((1,2)),ang=.5*math.atan2(o[CLS+3,y,x],o[CLS+2,y,x])); a['p']=a['p']/a['p'].sum(); a['s']=float(s[y,x])
        if all(math.hypot(a['x']-b['x'],a['y']-b['y'])>14 for b in out): out.append(a)
    return out
class Eye:
    def __init__(s,dev=None):
        import torch; s.t=torch; s.dev=dev or('cuda' if torch.cuda.is_available() else 'cpu'); s.n=net().to(s.dev); s.n.load_state_dict(torch.load(H+'/eye.pt',map_location=s.dev,weights_only=True)); s.n.eval()
    def raw(s,imgs):
        with s.t.no_grad(): return s.n(s.t.from_numpy(np.asarray(imgs))[:,None].to(s.dev).float()/127.5-1).cpu().numpy()
    def __call__(s,img): return decode(s.raw(img[None])[0])
def saved(n,f=H+'/out/train_set.npz'):
    import pickle
    if not os.path.exists(f): lab,im=data(n,1000); np.savez_compressed(f,im=im,lab=np.frombuffer(pickle.dumps(lab),'u1'))
    d=np.load(f); return pickle.loads(d['lab'].tobytes()),d['im']
def train(n=12000,ep=16):
    import torch,torch.nn.functional as F; torch.manual_seed(0); t0=time.time(); lab,im=saved(n); torch.backends.cudnn.benchmark=True; hm,rg,mk=targets(lab); print('pictures made',round(time.time()-t0),'s',flush=True)
    dv='cuda' if torch.cuda.is_available() else 'cpu'; X=torch.from_numpy(im)[:,None].to(dv); Y,R,M=[torch.from_numpy(a).to(dv) for a in(hm,rg,mk)]; f=net().to(dv); B=48; f[-1].bias.data[:CLS]=-4.; opt=torch.optim.AdamW(f.parameters(),2e-3,weight_decay=1e-3); sc=torch.amp.GradScaler(dv,enabled=dv=='cuda'); sch=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=ep*(n//B))
    for e in range(ep):
        P=torch.randperm(n,device=dv); tot=0
        for i in range(n//B):
            j=P[i*B:i*B+B]; 
            with torch.autocast(dv,torch.float16,enabled=dv=='cuda'): o=f(X[j].float()/127.5-1)
            o=o.float(); p=torch.sigmoid(o[:,:CLS]).clamp(1e-4,1-1e-4); y=Y[j]; pos=y>.999
            L=-(torch.where(pos,(1-p)**2*p.log(),(1-y)**4*p**2*(1-p).log())).sum()/pos.sum().clamp(min=1); m=M[j]; r=(o[:,CLS:]-R[j]).abs(); L=L+(r[:,:2]*m[:,:1]).sum()/m[:,0].sum().clamp(min=1)+.5*(r[:,2:]*m[:,1:]).sum()/m[:,1].sum().clamp(min=1)
            opt.zero_grad(); sc.scale(L).backward(); sc.step(opt); sc.update(); sch.step(); tot+=L.item()
        torch.save({k:v.cpu() for k,v in f.state_dict().items()},H+'/eye.pt')
        print(f'epoch {e+1} loss {tot/(n//B):.3f} {time.time()-t0:.0f} s',flush=True)
def exam(name,n,seed,**k):
    lab,im=data(n,seed,**k); E=Eye(); O=np.concatenate([E.raw(im[i:i+100]) for i in range(0,n,100)]); C=np.zeros((4,5),int); err=[]; an=[]; ghost=0
    for s,o in zip(lab,O):
        D=[d for d in decode(o)]
        for kk,x,y,a in s:
            if max(abs(x),abs(y))>55: 
                D=[d for d in D if math.hypot(d['x']-x,d['y']-y)>16]; continue
            b=min(D,key=lambda d:math.hypot(d['x']-x,d['y']-y),default=None)
            if b is None or math.hypot(b['x']-x,b['y']-y)>12: C[kk,4]+=1; continue
            D.remove(b); q=int(b['p'].argmax()); q=3 if q<3 and b['p'][q]<.8 else q; C[kk,q]+=1
            if q==kk and q<3: err.append(math.hypot(b['x']-x,b['y']-y))
            if kk==1 and q==1: an.append(abs((b['ang']-a+math.pi/2)%math.pi-math.pi/2))
        ghost+=sum(max(abs(d['x']),abs(d['y']))<=55 for d in D)
    good=C[:3].sum(); R=dict(pictures=n,good_parts=int(good),right=float(np.trace(C[:3,:3])/good),good_called_reject=float(C[:3,3].sum()/good),wrong_kind=float((C[:3,:3].sum()-np.trace(C[:3,:3]))/good),missed=int(C[:,4].sum()),bad_parts=int(C[3].sum()),bad_accepted=float(C[3,:3].sum()/max(1,C[3].sum())),ghosts=ghost,pos_err_median=float(np.median(err)),pos_err_99=float(np.percentile(err,99)),angle_err_99_deg=float(np.degrees(np.percentile(an,99))))
    print(name); print('   gear bracket bushing reject missed'); print(C); print('  ',{k:round(v,4) for k,v in R.items()},flush=True); return R
if __name__=='__main__':
    if sys.argv[1]=='train': train()
    r={'same kind of pictures':exam('same kind of pictures',2000,500000),'worse light, blur and noise':exam('worse light, blur and noise',2000,600000,hard=1.),'reject shapes it never saw':exam('reject shapes it never saw',2000,700000,unseen=True)}; json.dump(r,open(H+'/out/vision_exam.json','w'),indent=1)
