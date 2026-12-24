"""Checks the camera quad: solids, overlaps, screw paths, propeller gaps, camera view, weight and balance, and strength of the motor arm.
  python.exe quad/freecad/test_quad.py            (FreeCAD's own Python; uses the solver scripts in humanoid/freecad)"""
import sys,os,json,itertools,tempfile; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../../humanoid/freecad']
from build_quad import *; import numpy as np
import itertools,tempfile   # again: the star import above hides them
A=parts(); N={n:(k,s,g) for n,k,s,c,g in A}; out={}; bad=0
def say(ok,t):
    global bad; bad+=not ok; print(('ok    ' if ok else 'FAIL  ')+t,flush=True); out[t.split(':')[0]]=dict(ok=bool(ok),result=t.split(': ',1)[-1])
def common(a,b):
    if not a.BoundBox.intersect(b.BoundBox): return 0
    c=a.common(b); return c.Volume if c.Solids else 0
say(all(len(N[n][1].Solids)==1 and N[n][1].isValid() for n in N if N[n][0] in PRINT),'printed parts: each is one closed solid')
hit=[(a,b,round(v,2)) for a,b in itertools.combinations(N,2) if (v:=common(N[a][1],N[b][1]))>.05]; say(not hit,'overlaps: %d pairs of parts tried, %s'%(len(N)*(len(N)-1)//2,hit or 'none overlap'))
# a straight pin of screw size pushed down every screw line must only meet the part its insert sits in
def path(name,p,ax,L,into,d=2.95):
    c=cyl(p,d,L,ax); return [name+' meets '+n for n in N if N[n][0] not in into and common(c,N[n][1])>.3]
w=[]
for i,a in enumerate(ANG):
    for l in(-12.5,12.5): w+=path(f'shell screw {i+1}',(*P(a,50,l),-7),(0,0,1),25,())
    w+=path(f'arm screw {i+1}',(*P(a,42,0),-14),(0,0,1),32,()); w+=path(f'pod screw {i+1}',(*P(a,127,0),-13),(0,0,1),26,())
    h=S['motor_holes']/2
    for x in(-h,h):
        for y in(-h,h): w+=path(f'motor screw {i+1}',(*P(a,R+x,y),8.5),(0,0,1),6.4,('motor',))
for y in CAM: w+=path('camera screw',(59,y,-10),(1,0,0),12,())
for y in(-9.5,9.5): w+=path('mast screw',(-53.5,y,10),(0,0,1),11,())
for x,y in TRAY: w+=path('tray screw',(x,y,-23.9),(0,0,1),9,())
for x,y in PI: w+=path('computer screw',(x,y,-31.9),(0,0,1),3,('raspberry_pi',),2.4)
for x in(70,85): w+=path('eye screw',(x,0,7.5),(0,0,1),2.4,(),1.6)
for x,y in grid: w+=path('stack screw',(x,y,-11),(0,0,1),18,())
say(not w,'screw lines: 16 motor, 8 shell, 4 arm, 4 pod, 4 stack, 2 camera, 2 mast, 4 tray, 4 computer and 2 eye screws, %s'%(sorted(set(w)) or 'all clear'))
gap=min((N[a][1].distToShape(N[b][1])[0],a,b) for a in N if N[a][0]=='propeller' for b in N if b!=a and N[b][0]!='motor' and not(N[b][0]=='propeller' and b<a)); say(gap[0]>5,'propellers: nearest thing is %.1f mm away (%s and %s)'%(gap[0],gap[1],gap[2]))
say(True,'arm tube grip: %.0f mm in the body, %.0f mm in the motor pod'%(S['diagonal']-S['tube_start'],S['tube_start']+S['tube_length']-112))
# how wide can the FPV camera look before it sees a propeller or its own mount? lens at the front face
lens=V(93.5,0,-4); clear=0
for half in range(20,86,5):
    e=Part.makeCone(.1,.1+150*np.tan(np.radians(min(half,84))),150,lens,V(1,0,0)); s=[n for n in N if N[n][0]!='fpv_camera' and common(e,N[n][1])>1]
    if s: break
    clear=half
say(True,'FPV camera view (note, not a limit): clear to a %d degree cone%s'%(clear*2,'' if not s else ', then it sees '+', '.join(sorted({N[n][0] for n in s}))))
O=V(89.5,0,27); T=np.radians(TILT); q=App.Rotation(V(0,1,0),TILT); O=q.multVec(O-V(76,0,12))+V(76,0,12)   # the AI camera's picture, 66 by 41 degrees
tw,th=150*np.tan(np.radians(33)),150*np.tan(np.radians(20.5)); far=[O+q.multVec(V(150,sy*tw,sz*th)) for sy,sz in((1,1),(-1,1),(-1,-1),(1,-1))]; near=[O+(p-O)*.01 for p in far]
wires=[Part.makePolygon(p+p[:1]) for p in(near,far)]; see=Part.makeLoft(wires,True); s=[n for n in N if n!='eye_camera' and common(see,N[n][1])>1]; say(not s,'AI camera view: %s'%('sees '+', '.join(s) if s else 'nothing of the quad is in its picture, looking %d degrees down'%TILT))
extra=[('5 V supply and link wires',16,(0,-20,-14)),('screws and inserts',28,(0,0,0)),('motor wires',36,(0,0,0)),('receiver and video transmitter',37.6,(0,0,5)),('Remote ID module',16.5,(-45,-20,5)),('capacitor and power lead',30,(-45,0,5)),('strap and pads',14,(0,0,40))]
m=sum(N[n][2] for n in N)+sum(e[1] for e in extra); c=sum((np.array(N[n][1].CenterOfMass if hasattr(N[n][1],'CenterOfMass') else N[n][1].Solids[0].CenterOfMass)*N[n][2] for n in N),np.zeros(3))+sum((np.array(e[2],float)*e[1] for e in extra),np.zeros(3)); c/=m
I=np.zeros(3)
for n in N:
    s=N[n][1]; s=s if s.ShapeType=='Solid' else s.Solids[0]; M=s.MatrixOfInertia; r=np.array(s.CenterOfMass)-c; I+=N[n][2]*(np.array([M.A11,M.A22,M.A33])/s.Volume+[r[1]**2+r[2]**2,r[0]**2+r[2]**2,r[0]**2+r[1]**2])*1e-9
for _,g,p in extra: r=np.array(p,float)-c; I+=g*np.array([r[1]**2+r[2]**2,r[0]**2+r[2]**2,r[0]**2+r[1]**2])*1e-9
say(m<1300,'take-off weight: %.0f g'%m); say(np.hypot(c[0],c[1])<5,'balance point: %.1f mm forward, %.1f mm left, %.1f mm above the arms (aim: within 5 mm of the middle)'%tuple(c)); out['inertia_kg_m2']=[round(x,5) for x in I]
say(4*770/m>2,'lift: about 770 g a motor within the battery\'s 45 A gives %.1f times the weight (calculated, not a bench test)'%(4*770/m))
# plastic round each heat-set insert: the thickest ring, over the 5.7 mm an insert fills, that is solid all the way round
def ring_wall(shape,p,ax,L=5.7):
    ok=0
    for t in np.arange(1,4.01,.1):
        r=cyl(p,IN+2*t,L,ax).cut(cyl(p,IN+.02,L,ax))
        if r.Volume-common(r,shape)>.003*r.Volume: break
        ok=t
    return ok
lo,up=N['lower_shell'][1],N['upper_shell'][1]
wall=dict(shell=min(ring_wall(lo,(*P(a,50,l),-5.8),(0,0,1)) for a in ANG for l in(-12.5,12.5)),arm=min(ring_wall(lo,(*P(a,42,0),-14),(0,0,1)) for a in ANG),stack=min(ring_wall(lo,(x,y,-16.8),(0,0,1)) for x,y in grid),
 camera=min(ring_wall(lo,(59.2,y,-10),(1,0,0)) for y in CAM),mast=min(ring_wall(up,(-53.5,y,12.2),(0,0,1)) for y in(-9.5,9.5)))
say(min(wall.values())>=1.6,'plastic round the inserts: '+', '.join(f'{k} {v:.1f} mm' for k,v in wall.items())+' (aim: 1.6 mm or more)')
w=[]
for x in(-h,h):
    for y in(-h,h): d=cyl((R+x,y,-60),6.4,70); w+=[k for k in('lower_shell','upper_shell','motor_pod_1','arm_tube_1') if common(d.rotated(V(),V(0,0,1),45),N[k][1])>.01]
say(not w,'motor screws: a driver reaches all four from below, plate is 5.0 mm, so an M3x8 goes %.1f mm into the motor and an M3x10 goes %.1f mm (measure the thread depth first)'%(8-5,10-5))
b=N['battery'][1]; near=min((b.distToShape(N[n][1])[0],n) for n in N if n not in('battery','upper_shell')); strap=[box((-9.5,g*36.5-1,12.7),(9.5,g*36.5+1,64.5)) for g in(-1,1)]+[box((-9.5,-37.5,12.7),(9.5,37.5,14.7)),box((-9.5,-37.5,63.4),(9.5,37.5,65.4))]
w=sorted({n for n in N for t in strap if common(t,N[n][1])>.01}); say(not w and near[0]>3,'battery and strap: a 19 x 2 mm strap loop %s; the battery is %.1f mm from the next part (%s)'%('clears everything' if not w else 'meets '+str(w),near[0],near[1]))
big=max(max(f().BoundBox.XLength,f().BoundBox.YLength,f().BoundBox.ZLength) for f,_,_ in PRINT.values()); say(big<=250,'printer: longest side of any printed part is %.0f mm (bed 256 mm)'%big)
if '--quick' not in sys.argv:
    from fem import mesh,solve,mises,cyl as on_cyl,face,pads
    W=tempfile.mkdtemp().replace('\\','/'); T=2.36*9.81   # motor's published peak thrust, far more than the battery can feed
    def stress(name,shape,sizes,fix,cases,E,limit,why):
        for k,load in cases.items():
            r=[]
            for i,(size,curve,least) in enumerate(sizes):   # each load on two meshes: if they disagree the number is not to be trusted
                f=f'{name}_{i}'.replace(' ','_')
                try: X,tri,tet=mesh(shape,size,W,f,curve=curve,hmin=least); res,near,held=solve(X,tri,tet,fix,{k:load},W,f,E=E,nu=.36)
                except Exception as e: print('   solver stopped:',str(e)[-200:].replace('\n',' ')); continue
                ids,Sg,U,rf=res[k]; s=mises(Sg)[~np.isin(ids,near)]; r.append((np.percentile(s,99.95),s.max(),np.linalg.norm(U,axis=1).max()))
            if len(r)<len(sizes): say(False,f'{name}, {k}: not solved on every mesh'); continue
            top=max(q[1] for q in r); say(limit/top>2,f'{name}, {k}: highest stress {r[0][1]:.1f} and {r[1][1]:.1f} MPa on the coarse and fine mesh, of about {limit} ({why}), {limit/top:.1f} times margin, moves {r[1][2]:.2f} mm')
    leg=S['leg_bottom']; ph=[(R+x,y) for x in(-h,h) for y in(-h,h)]
    stress('motor pod',pod(),[(3,8,1),(2.2,10,.8)],on_cyl('x',(0,0),TB/2,112,143),{'motor at full peak thrust':[(pads('z',15,ph,3.2),(0,0,T),(0,0,350),(R,0,15))],'hard landing, 60 N up and 20 N sideways on one leg':[(face('z',leg),(0,20,60),(0,0,0),None)]},4500,40,'nylon-carbon across the layers, estimate')
    body=lower().fuse(upper()).removeSplitter(); body.rotate(V(),V(0,0,1),-45); body=body.common(box((0,-34,-30),(90,34,30))); body=max(body.Solids,key=lambda b:b.Volume); grip=lambda x:on_cyl('x',(0,0),TB/2,*x)
    stress('body shells',body,[(6,6,2.5),(3.5,8,1.6)],face('x',0),{'arm root at full peak thrust, cut and held through the middle':[(grip((33,67)),(0,0,T),(0,-T*(R-50),0),(50,0,0))]},2800,25,'PETG-carbon across the layers, estimate')
print('%d checks, %d failed'%(sum(isinstance(v,dict) for v in out.values()),bad)); os.makedirs(H+'/results',exist_ok=True); json.dump(out,open(H+'/results/checks.json','w',newline='\n'),indent=1)
sys.stdout.flush(); sys.exit(bad>0)
