"""Writes the MuJoCo models from links.json: robot.xml (the robot alone) and cell.xml (robot in its work cell).
python humanoid/model/build_model.py      Metres, kilograms. The robot faces -y, its left is +x."""
import json,os
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/links.json')); L=D['links']; J=D['joints']
# motor: peak Nm, continuous Nm, no-load rad/s, reflected rotor inertia kg m2 (estimate), dry friction Nm (estimate)
RS03=(60,20,20.4,.02,.4); RS02=(17,6,42.9,.0042,.2); RS00=(14,5,33,.001,.15); RS05=(5.5,1.6,50.3,.0007,.08); HAND=(.33,.11,11.5,.0002,.02)
MOTOR={'hip_pitch':RS03,'hip_roll':RS03,'hip_yaw':RS02,'knee':RS03,'waist_turn':RS02,'neck_turn':RS05,'head_nod':RS05,'shoulder_pitch':RS03,'shoulder_roll':RS02,'arm_yaw':RS00,'elbow':RS02,'wrist_twist':RS05,'wrist_bend':RS05}
COL=dict(cover='.93 .94 .95 1',metal='.55 .58 .62 1',dark='.12 .13 .15 1',rubber='.16 .16 .17 1',visor='.05 .06 .08 1',trim='.95 .45 .1 1')
f=lambda v:' '.join('%.6g'%x for x in v); short=lambda n:n.replace('leg_l.','').replace('arm_l.','').replace('hand.','').replace('_out','')
kids={}
for j in J: kids.setdefault(j['parent'],[]).append(j)
meshes=set(); EQ=[]; acts=[]; tend=[]
def limb(c): return c.startswith(('leg_l','arm_l'))
def contact(n,s,o):
    """simple solid shapes that can touch things; the detailed meshes are only for show"""
    b=np.array(L[n]['box']); g=[]; k=short(n)
    def box(lo,hi,cl,extra=''): lo,hi=np.array(lo),np.array(hi); c=(lo+hi)/2-o; c[0]*=s; g.append(f'<geom class="{cl}" type="box" pos="{f(c)}" size="{f((hi-lo)/2)}" {extra}/>')
    def cap(a,e,r,cl): a,e=np.array(a)-o,np.array(e)-o; a[0]*=s; e[0]*=s; g.append(f'<geom class="{cl}" type="capsule" fromto="{f([*a,*e])}" size="{r}"/>')
    if k=='foot': box([b[0][0],-.100,0],[b[1][0],b[1][1],.02],'sole')
    elif k=='toe': box(b[0],[b[1][0],-.112,.02],'sole')
    elif k=='shin': cap([.118,0,.38],[.118,0,.16],.046,'body')
    elif k=='thigh': cap([.118,0,.64],[.118,0,.46],.052,'body')
    elif k=='upper_arm': cap([.214,0,1.10],[.214,0,.96],.040,'body')
    elif k=='forearm': cap([.214,0,.93],[.214,0,.82],.040,'body')
    elif k=='palm': box([.203,-.045,.648],[.230,.045,.735],'pad')
    elif k in('index_a','index_b','index_c','middle_a','middle_b','middle_c','ring_a','ring_b','ring_c','little_a','little_b','little_c','thumb_a','thumb_b'):
        z1,z0=b[1][2]-.006,b[0][2]+.007; x=.214 if 'thumb' not in k else .210; y=(b[0][1]+b[1][1])/2; cap([x,y,z1],[x,y,z0],.0072,'pad')
    elif k=='pelvis': box([-.10,-.08,.74],[.10,.08,.90],'body')
    elif k=='chest': box([-.135,-.10,1.0],[.135,.10,1.28],'body')
    elif k=='head_frame': cap([0,-.01,1.40],[0,-.01,1.44],.07,'body')
    return g
def body(n,o,j,s,ind):
    """s is -1 for the mirrored right side. Joint axes are pseudo-vectors, so a mirror flips their y and z."""
    l=L[n]; at=np.array(j['at']) if j else np.zeros(3); p=at-o; p[0]*=s; sd={1:'_l',-1:'_r'}[s] if limb(n) else ''; nm=short(n)+sd; sp='  '*ind; r=[]
    r.append(f'{sp}<body name="{nm}" pos="{f(p)}">')
    if j:
        a=np.array(j['axis'])*([1,1,1] if s>0 else [1,-1,-1]); jn=short(j['name']).replace('pitch_l','pitch')+sd; key=short(j['name']).replace('pitch_l','pitch').replace('chain','')
        m=MOTOR.get(key); lim=j['limit']; ex=''
        if key in('ankle_pitch','ankle_roll'): c=2*(1 if key=='ankle_pitch' else (25/55)**2); m=(0,0,0,RS02[3]*c,.2*(1 if key=='ankle_pitch' else .45))
        elif key=='toe_bend': ex='stiffness="6" damping="0.05"'; m=(0,0,0,.0002,0)          # 104.7 Nmm per degree in the design
        elif key=='waist_bend': m=(0,0,0,.5,8)                                               # two lead-screw actuators
        elif m is None: m=HAND if j['follows'] is None else (0,0,0,.00005,.002)
        rng=f'range="{lim[0]} {lim[1]}"' if lim else 'range="-10 85"'
        r.append(f'{sp}  <joint name="{jn}" axis="{f(a)}" {rng} armature="{m[3]}" frictionloss="{m[4]}" damping="{.05 if m[1]>=1 else .002}" {ex}/>' if key!='toe_bend' else f'{sp}  <joint name="{jn}" axis="{f(a)}" {rng} armature="{m[3]}" {ex}/>')
        if j['follows']:
            k=short(j['follows'])+sd; EQ.append(f'    <joint joint1="{jn}" joint2="{k}" polycoef="{-j["ratio"]*np.radians(j["start"]):.6g} {j["ratio"]} 0 0 0" solref="0.004 1"/>')
        elif m[0]>0: acts.append((jn,m))
        elif key=='waist_bend': acts.append((jn,None))
    else: r.append(f'{sp}  <freejoint name="base"/>'); r.append(f'{sp}  <site name="imu" pos="0 0 .86"/>')
    c=(np.array(l['com'])-at)*[s,1,1]; I=np.array(l['I'])*np.outer([s,1,1],[s,1,1])
    I=I+np.eye(3)*1e-7
    r.append(f'{sp}  <inertial pos="{f(c)}" mass="{l["kg"]:.6g}" fullinertia="{f([I[0,0],I[1,1],I[2,2],I[0,1],I[0,2],I[1,2]])}"/>')
    for k in l['mesh']:
        mn=n.replace('.','_')+'-'+k; meshes.add((mn,s)); r.append(f'{sp}  <geom class="show" mesh="{mn}{"" if s>0 else "-r"}" material="{k}" pos="{f(-at*[s,1,1])}"/>')
    r+= [sp+'  '+g for g in contact(n,s,at)]
    if short(n)=='foot': r.append(f'{sp}  <site name="sole{sd}" pos="{f((np.array([.118,-.012,0])-at)*[s,1,1])}"/>')
    if short(n)=='palm': r.append(f'{sp}  <site name="grip{sd}" pos="{f((np.array([.214,0,.61])-at)*[s,1,1])}"/>')
    for q in kids.get(n,[]):
        r+=body(q['child'],at,q,s,ind+1)
        if limb(q['child']) and not limb(n): r+=body(q['child'],at,q,-1,ind+1)
    r.append(f'{sp}</body>'); return r
B=body('pelvis',np.zeros(3),None,1,2); A=[]
for n,m in acts:
    if m is None: A.append(f'    <position name="{n}" joint="{n}" kp="4000" kv="200" forcerange="-42 42" ctrlrange="-0.087 0.524"/>')
    else: A.append(f'    <motor name="{n}" joint="{n}" ctrlrange="-{m[0]} {m[0]}" user="{m[0]} {m[1]} {m[2]}"/>')
for s in 'lr':
    for c,k in(('a',-25/55),('b',25/55)):
        tend.append(f'    <fixed name="calf_{c}_{s}"><joint joint="ankle_pitch_{s}" coef="1"/><joint joint="ankle_roll_{s}" coef="{k*(1):.6g}"/></fixed>')
        A.append(f'    <motor name="calf_{c}_{s}" tendon="calf_{c}_{s}" ctrlrange="-17 17" user="17 6 42.9"/>')
ME='\n'.join(f'    <mesh name="{m}{"" if s>0 else "-r"}" file="{m}.stl"{"" if s>0 else " scale=\"-1 1 1\""}/>' for m,s in sorted(meshes))
MA='\n'.join(f'    <material name="{k}" rgba="{v}"/>' for k,v in COL.items())
def xml(world,extra=''): return f'''<mujoco model="humanoid helper robot">
  <!-- made by build_model.py from the 3D design; change that, not this -->
  <compiler angle="degree" meshdir="mesh" autolimits="true" balanceinertia="true"/>
  <option timestep="0.001" integrator="implicitfast" cone="elliptic" impratio="10"/>
  <size nuser_actuator="3"/>
  <default>
    <default class="show"><geom type="mesh" contype="0" conaffinity="0" group="2" density="0"/></default>
    <default class="sole"><geom contype="1" conaffinity="6" group="3" friction="0.9 0.01 0.001" condim="4" solref="0.008 1" solimp="0.9 0.98 0.002"/></default>
    <default class="body"><geom contype="2" conaffinity="7" group="3" friction="0.4"/></default>
    <default class="pad"><geom contype="4" conaffinity="4" group="3" friction="0.8 0.01 0.001" condim="4" solref="0.006 1" margin="0.001"/></default>
    <default class="floor"><geom contype="7" conaffinity="7" friction="0.9 0.01 0.001"/></default>
    <default class="thing"><geom contype="7" conaffinity="7" friction="0.5 0.005 0.0005" condim="4"/></default>
  </default>
  <asset>
{ME}
{MA}
    <texture name="grid" type="2d" builtin="checker" rgb1=".78 .8 .82" rgb2=".72 .74 .77" width="256" height="256"/><material name="floor" texture="grid" texrepeat="10 10"/>
  </asset>
  <worldbody>
    <light pos="0 -2 4" dir="0 .4 -1"/><geom name="floor" class="floor" type="plane" size="8 8 .1" material="floor"/>
{chr(10).join(B)}
{world}  </worldbody>
  <equality>
{chr(10).join(EQ)}
  </equality>
  <contact>
{chr(10).join(f'    <exclude body1="{a}_{s}" body2="{b}_{s}"/>' for s in 'lr' for a,b in(('thigh','shin'),('foot','toe'),('upper_arm','forearm'),('forearm','palm')))}
{chr(10).join(f'    <exclude body1="{a}" body2="{b}_{s}"/>' for s in 'lr' for a,b in(('pelvis','thigh'),('chest','upper_arm')))}
    <exclude body1="pelvis" body2="chest"/><exclude body1="chest" body2="head_frame"/>
  </contact>
  <tendon>
{chr(10).join(tend)}
  </tendon>
  <actuator>
{chr(10).join(A)}
  </actuator>
</mujoco>
'''
# --- the work cell: a bench, a second bench, a shelf, and a 400 x 300 mm tote holding shop bins. A 120 mm wide handle board sticks out 50 mm at each short end.
TOTE=dict(x=.200,y=.150,h=.170,t=.004,rim=.050,ledge=.060)
def tote(kg,bench):
    t=TOTE; w=t['t']/2; g='class="thing"'; r=['    <body name="tote" pos="0 -1.0 %.4f">'%bench,'      <freejoint name="tote"/>']
    P=[((0,0,w),(t['x'],t['y'],w)),((t['x']-w,0,t['h']/2),(w,t['y'],t['h']/2)),((-t['x']+w,0,t['h']/2),(w,t['y'],t['h']/2)),((0,t['y']-w,t['h']/2),(t['x'],w,t['h']/2)),((0,-t['y']+w,t['h']/2),(t['x'],w,t['h']/2))]
    P+=[((s*(t['x']+t['rim']/2),0,t['h']-.003),(t['rim']/2,t['ledge'],.003)) for s in(1,-1)]
    vol=sum(8*a*b*c for _,(a,b,c) in P); own=1.4
    for p,s in P: r.append(f'      <geom {g} type="box" pos="{f(p)}" size="{f(s)}" mass="{own*8*s[0]*s[1]*s[2]/vol:.5f}" rgba=".16 .42 .75 1"/>')
    n=0
    for x in(-.128,0,.128):
        for y in(-.066,.066): r.append(f'      <geom {g} name="load{n}" type="box" pos="{x} {y} {.004+.025:.4f}" size=".060 .052 .025" mass="{max(kg-own,.06)/6:.5f}" rgba=".95 .62 .15 1"/>'); n+=1
    return r+['    </body>']
def bench(name,x,y,h,yaw=0): return [f'    <body name="{name}" pos="{x} {y} 0" euler="0 0 {yaw}">',f'      <geom class="thing" type="box" pos="0 0 {h-.015:.4f}" size=".50 .25 .015" rgba=".74 .6 .42 1"/>']+[f'      <geom class="thing" type="box" pos="{a} {b} {(h-.03)/2:.4f}" size=".02 .02 {(h-.03)/2:.4f}" rgba=".3 .32 .35 1"/>' for a in(-.47,.47) for b in(-.22,.22)]+['    </body>']
def shelf(x,y,yaw): 
    r=[f'    <body name="shelf" pos="{x} {y} 0" euler="0 0 {yaw}">']+[f'      <geom class="thing" type="box" pos="{a} {b} .7" size=".015 .015 .7" rgba=".3 .32 .35 1"/>' for a in(-.5,.5) for b in(-.2,.2)]
    return r+[f'      <geom class="thing" type="box" pos="0 0 {z}" size=".5 .2 .01" rgba=".66 .68 .7 1"/>' for z in(.15,.55,1.0,1.39)]+['    </body>']
def cell(kg=3.,h=.75): return xml('\n'.join(bench('bench_a',0,-1.42,h)+bench('bench_b',1.75,-.35,h,90)+shelf(-1.7,-.6,-90)+tote(kg,h).__class__([l.replace('0 -1.0','0 -1.33') for l in tote(kg,h)]))+'\n')
if __name__=='__main__':
    open(H+'/robot.xml','w',newline='\n').write(xml('')); open(H+'/cell.xml','w',newline='\n').write(cell())
    for kg in(2,5): open(H+f'/cell_{kg}kg.xml','w',newline='\n').write(cell(kg))
    print('robot.xml and cell.xml written:',len(acts)+4,'motors,',len(J)*2-4,'joints')
