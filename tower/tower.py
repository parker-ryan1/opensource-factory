"""Runs the storage tower and remembers what is where. python tower/tower.py COM6 home | store "M3 screws" | fetch "M3 screws" | done | list     (needs: pip install pyserial)
Bins go in and out through one place, the hatch: level 1, middle column. store: put your bin there first. fetch: brings the bin there; say done when you have taken it."""
import json,os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim',H+'/../binlift']
from layout import *; import lift; from shop import Trouble,Usb
HATCH=(1,2)
class Tower(lift.Lift):
    def __init__(s,m,path=None):
        super().__init__(m); s.path=path; s.at={}
        if path and os.path.exists(path): s.at={tuple(map(int,k.split(','))):v for k,v in json.load(open(path)).items()}
    def ready(s,p): pass                                                       # the rack is always there
    def spot(s,p,c): return BIN_X,COLS[c]
    def save(s):
        if s.path: json.dump({f'{a},{b}':v for (a,b),v in s.at.items()},open(s.path+'.new','w')); os.replace(s.path+'.new',s.path)
    def move(s,a,b):
        if b in s.at: raise Trouble(f'place {b} is taken by {s.at[b]}')
        if not s.take(*a):
            n=s.at.pop(a,'a bin'); s.save(); raise Trouble(f'{n} is not in place {a}: someone has moved it')
        try: s.put(*b)
        except Trouble as e: s.at.pop(a,None); s.save(); raise Trouble(f'{e}. The bin is on the tray or half way: take it out by hand, then HOME')
        s.at[b]=s.at.pop(a,'?'); s.save()
    def free(s):
        F=[(l,c) for l in range(6) for c in range(5) if (l,c)!=HATCH and (l,c) not in s.at]; return min(F,key=lambda p:abs(LEVELS[p[0]]-LEVELS[1])/20+abs(COLS[p[1]])/150) if F else None      # nearest in time
    def store(s,name):
        if name in s.at.values(): raise Trouble(f'{name} is already stored: use another name')
        if HATCH in s.at: raise Trouble(f'{s.at[HATCH]} is still in the hatch: take it out and say done')
        p=s.free()
        if not p: raise Trouble('the tower is full')
        s.at[HATCH]=name; s.move(HATCH,p); return p
    def fetch(s,name):
        p=next((k for k,v in s.at.items() if v==name),None)
        if not p: raise Trouble(f'no {name} in the tower')
        if p!=HATCH: s.move(p,HATCH)
        return HATCH
    def done(s): s.at.pop(HATCH,None); s.save()
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    if a[1]=='list': [print(k,v) for k,v in sorted(Tower(None,H+'/stock.json').at.items())]; sys.exit()
    t=Tower(Usb(a[0]),H+'/stock.json'); t.holding=t.m.inputs()[1]
    try: print({'home':t.home,'store':lambda:t.store(a[2]),'fetch':lambda:t.fetch(a[2]),'done':t.done}[a[1]]() or 'done')
    except Trouble as e: sys.exit(f'STOPPED: {e}')
