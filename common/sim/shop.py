"""Shared by every machine's program and simulation.
Machine: talks to a real machine over USB (Usb) or to its real control code running in a pretend world (Sim). Both have do(), go() and status()."""
import ctypes as C,os,shutil,subprocess,sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Trouble(Exception): pass
class Machine:
    stop_wanted=staticmethod(lambda:False)          # checked while waiting; the waiting thread itself sends STOP, so replies never get mixed up
    def do(s,c):
        r=s.ask(c)
        if not r.startswith('OK'): raise Trouble(f'{c}: {r}')
        return r
    def go(s,c,limit=120):
        """start a motion and wait for it; returns what the machine said when it finished"""
        s.clear(); s.do(c); e=s.wait(limit)           # old messages must not be taken for this move's result
        if not e.startswith('DONE') or 'early' in e: raise Trouble(f'{c}: {e}')
        return e
    def set(s,n,v): s.do(f'SET {n} {int(v)}')
    def inputs(s): r=s.do('STATUS').split(); return [x=='1' for x in r[r.index('IN')+1]]          # probe, aux0..aux3
    def count(s): r=s.do('STATUS').split(); return int(next(x[1:] for x in r if x[0]=='N'))                     # times the probe input has come on
class Usb(Machine):
    def __init__(s,port):
        import serial; s.p=serial.Serial(port,115200,timeout=.1); s.ev=[]
    def line(s,limit):
        import time; e=time.time()+limit
        while time.time()<e:
            l=s.p.readline().decode(errors='replace').strip()
            if l: return l
        raise Trouble('the machine stopped answering')
    def ask(s,c):
        s.p.write((c+'\n').encode())
        while True:
            l=s.line(3)
            if l.startswith(('OK','ERR')): return l
            s.ev.append(l)
    def wait(s,limit):
        import time; e=time.time()+limit; sent=False
        while time.time()<e:
            if s.stop_wanted() and not sent: s.p.write(b'STOP\n'); sent=True
            l=s.ev.pop(0) if s.ev else s.p.readline().decode(errors='replace').strip()
            if l.startswith(('DONE','FAULT')): return l
        raise Trouble('took too long')
    def pause(s,t): import time; time.sleep(t)
    def clear(s): s.ev=[]; s.p.reset_input_buffer()
def build(name):
    """compiles the machine's control code into a library for this computer"""
    out=f'{ROOT}/{name}/out/core.{"dll" if os.name=="nt" else "so"}'; src=[f'{ROOT}/common/sim/core.cpp',f'{ROOT}/common/axis_core.h',f'{ROOT}/{name}/firmware/machine.h']; os.makedirs(os.path.dirname(out),exist_ok=True)
    if not os.path.exists(out) or os.path.getmtime(out)<max(map(os.path.getmtime,src)):
        cc=['zig','c++','-w'] if shutil.which('zig') else ['g++','-fPIC']; h=os.path.relpath(src[2],ROOT+'/common/sim').replace(os.sep,'/')
        subprocess.run(cc+['-std=c++17','-O2','-shared',f'-DMACHINE_H="{h}"',src[0],'-o',out],check=True,cwd=ROOT)
    return out
class Sim(Machine):
    """world: object that may define touch(sim)->(axis letter, position, direction) or None, inputs(sim)->[aux0..3], moved(sim,seconds)"""
    def __init__(s,name,world,start=None):
        L=s.L=C.CDLL(build(name)); L.make_core.restype=C.c_void_p; L.core_cmd.restype=C.c_char_p; L.core_cmd.argtypes=[C.c_void_p,C.c_char_p]; L.free_core.argtypes=[C.c_void_p]
        L.core_run.argtypes=[C.c_void_p,C.POINTER(C.c_float)]+[C.c_int]*5+[C.c_float]*2+[C.c_char_p,C.c_char_p]; s.c=L.make_core(); s.n=L.n_axes(); s.name=[]; s.r=(C.c_float*4)()
        for k in range(s.n):
            n,lo,hi,d=C.c_char(),C.c_float(),C.c_float(),C.c_int(); L.axis_info(k,C.byref(n),C.byref(lo),C.byref(hi),C.byref(d)); s.name.append(n.value.decode()); s.r[k]=start[k] if start else (lo.value+hi.value)/2
        s.w=world; s.t=0.; s.power=True; s.door=True; s.jam=0; s.swb=0; s.on=[0]*8; s.ev=[]; s.at=None; s.hook=None; s.slice=10
    def __del__(s):
        if getattr(s,'c',None): s.L.free_core(s.c); s.c=None
    def clear(s): s.ev=[]
    def pos(s,a): return s.r[s.name.index(a)]
    def run(s,sec):
        """advance time, a slice at a time so the world can follow"""
        left=round(sec/.002)
        while left>0:
            n=min(left,s.slice); t=s.w.touch(s) if hasattr(s.w,'touch') else None; x=s.w.inputs(s) if hasattr(s.w,'inputs') else []
            bits=s.power|s.door<<1|sum(bool(v)<<(3+i) for i,v in enumerate(x)); ev=C.create_string_buffer(128); on=C.create_string_buffer(8)
            k=s.L.core_run(s.c,s.r,n,bits,s.jam,s.swb,s.name.index(t[0]) if t else -1,t[1] if t else 0,t[2] if t else 1,ev,on); s.on=[b for b in on.raw]; s.t+=k*.002; left-=k
            if hasattr(s.w,'moved'): s.w.moved(s,k*.002)
            if s.hook: s.hook(s)
            if ev.value: s.ev.append(ev.value.decode()); return
    def ask(s,c): s.run(.01); r=s.L.core_cmd(s.c,c.encode()).decode(); return r
    def wait(s,limit):
        e=s.t+limit; sent=False
        while s.t<e:
            if s.ev: return s.ev.pop(0)
            if s.stop_wanted() and not sent: s.L.core_cmd(s.c,b'STOP'); sent=True
            s.run(.1)
        raise Trouble('took too long')
    def pause(s,t): e=s.t+t; [s.run(e-s.t) for _ in iter(lambda:s.t<e-1e-6,False)]
