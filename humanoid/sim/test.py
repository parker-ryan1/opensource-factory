"""Runs the simulator many times with different troubles and counts what happens. python humanoid/sim/test.py [group] [NAME=value ...]"""
import subprocess,sys,os,re,json
from concurrent.futures import ThreadPoolExecutor
EXE=os.path.abspath(os.environ.get('SIM','humanoid/out/sim.exe'))
def run(t):
    name,args,env=t; e={**os.environ,**{k:str(v) for k,v in env.items()}}
    try: o=subprocess.run([EXE,*map(str,args)],env=e,capture_output=True,text=True,timeout=int(os.environ.get("LIMIT",3600))).stdout
    except subprocess.TimeoutExpired: o='TIMEOUT'
    why=re.search(r'stopped: (.*)',o); mark=re.search(r'tote (\d+) mm',o); end=re.search(r'(standing|FELL) after ([\d.]+)',o)
    ok=('DELIVERED' in o and 'NOT DEL' not in o) if args[0]=='fetch' else bool(end) and end[1]=='standing'
    return name,ok,(why[1] if why else ('%s mm off'%mark[1] if mark else (end[1] if end else 'no result'))),(float(end[2]) if end else 0)
def groups():
    G={}
    G['fetch']=[('fetch noise seed %d'%s,['fetch'],dict(NOISE=1,SEED=s)) for s in range(1,11)]
    G['fetchodd']=[('fetch: slippery floor 0.5',['fetch'],dict(NOISE=1,MU=.5)),('fetch: tote 2 kg',['fetch'],dict(NOISE=1,CELL='cell_2kg.xml')),('fetch: tote 5 kg',['fetch'],dict(NOISE=1,CELL='cell_5kg.xml')),('fetch: robot 2 kg heavier than it thinks',['fetch'],dict(NOISE=1,HEAVY=2))]
    G['push']=[('standing, %d N shove for 0.1 s %s'%(n,d),['stand',x*n,y*n],dict(NOISE=1)) for n in(60,100,140) for d,x,y in(('forward',0,-1),('back',0,1),('left',1,0),('right',-1,0))]
    G['walk']=[('walk 1.2 m forward',['walk',0,-1.2],dict(NOISE=1)),('walk 0.6 m back',['walk',0,.6],dict(NOISE=1)),('walk 1 m sideways',['walk',1,0],dict(NOISE=1)),('walk and turn 90',['walk',1,-1,90],dict(NOISE=1)),('walk and turn 180',['walk',0,-1,180],dict(NOISE=1)),('walk, friction 0.4',['walk',1,-1,90],dict(NOISE=1,MU=.4)),('walk, friction 0.25',['walk',1,-1,90],dict(NOISE=1,MU=.25)),('walk, 2 kg heavier than it thinks',['walk',1,-1,90],dict(NOISE=1,HEAVY=2)),('walk, 5 kg heavier than it thinks',['walk',1,-1,90],dict(NOISE=1,HEAVY=5))]
    return G
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if '=' not in x]; extra=dict(x.split('=') for x in sys.argv[1:] if '=' in x); G=groups(); T=[(n,g,{**e,**extra}) for k in (a or G) for n,g,e in G[k]]
    R=[]
    with ThreadPoolExecutor(int(os.environ.get('JOBS',6))) as p:
        for r in p.map(run,T): R.append(r); print('%-46s %-5s %s (%.0f s)'%(r[0],'ok' if r[1] else 'FAIL',r[2],r[3]),flush=True)
    print('%d of %d passed %s'%(sum(r[1] for r in R),len(R),extra or ''))
