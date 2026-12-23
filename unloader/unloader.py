"""Runs the print farm unloader. python unloader/unloader.py COM6 home | run | swap 0     (needs: pip install pyserial)
swap: takes the finished sheet out of printer 0 (lower) or 1 (upper), parks it in the rack and slides a clean one in. run: waits for each printer's finished signal and swaps by itself.
The finished signal must mean finished AND cooled down, with the bed forward and the head out of the way."""
import json,os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from shop import Trouble,Usb
BEDS=(638.,1188.); CLEAN=(173.,188.,203.,218.); DONE=(238.,408.); JAW=6.5; REACH=305.; PEEL=12.; SAFE_Z=450.        # height of each sheet; the jaw's gap is 6.5 above the tray
class Unloader:
    def __init__(s,m,path=None): s.m=m; s.path=path; s.clean=[1]*4; s.done=[0]*2; path and os.path.exists(path) and s.__dict__.update(json.load(open(path)))
    def save(s): s.path and json.dump(dict(clean=s.clean,done=s.done),open(s.path,'w'))
    def refill(s): s.clean=[1]*4; s.done=[0]*2; s.save()
    def home(s): s.m.set(1,0); s.m.pause(.5); s.m.go('HOME',300)
    def take(s,z,peel=0):
        m=s.m
        if m.inputs()[1]: raise Trouble('there is already a sheet on the tray')
        m.set(1,0); m.go(f'MOVE Z{z-JAW:.2f}',200); m.go(f'MOVE X{REACH}'); m.set(1,1); m.pause(.6)
        if peel: m.go(f'MOVE Z{z-JAW+peel:.2f} F4')                             # lift the tab first: peeling takes far less force than sliding
        m.go('MOVE X0 F40'); m.pause(.2)
        if not m.inputs()[1]: m.set(1,0); raise Trouble('no sheet came out: the jaw slipped or the place was empty')
    def put(s,z):
        m=s.m
        if not m.inputs()[1]: raise Trouble('no sheet on the tray')
        m.go(f'MOVE Z{z+2:.2f}',200); m.go(f'MOVE X{REACH} F40'); m.set(1,0); m.pause(.5); m.go(f'MOVE Z{z-JAW:.2f} F4'); m.go('MOVE X0'); m.pause(.2)
        if m.inputs()[1]: raise Trouble('the sheet came back with the jaw')
    def swap(s,i):
        if 1 not in s.clean: raise Trouble('no clean sheets left: refill the rack')
        if 0 not in s.done: raise Trouble('no room for a finished sheet: empty the rack')
        c,d=s.clean.index(1),s.done.index(0); s.take(BEDS[i],PEEL); s.put(DONE[d]); s.done[d]=1; s.save(); s.clean[c]=0; s.save(); s.take(CLEAN[c]); s.put(BEDS[i]); s.m.go(f'MOVE Z{SAFE_Z}',200)
if __name__=='__main__':
    import time; a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    u=Unloader(Usb(a[0]),H+'/rack.json')
    try:
        if a[1]=='home': u.home()
        elif a[1]=='refill': u.refill()
        elif a[1]=='swap': u.swap(int(a[2]))
        else:
            seen=[False]*2
            while True:
                f=u.m.inputs()[2:4]
                for i in(0,1):
                    if f[i] and not seen[i]: print('printer',i); u.swap(i)
                    seen[i]=f[i]
                time.sleep(1)
    except Trouble as e: sys.exit(f'STOPPED: {e}')
