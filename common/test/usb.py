"""Tests the USB side of shop.py against a pretend serial port running the bin lift's real control code. python common/test/usb.py"""
import sys,os,threading,time,types; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../sim']; import shop
class Port:
    def __init__(s,*a,timeout=0,**k): s.m=shop.Sim('binlift',object()); s.o=[]; s.k=threading.Lock(); s.b=b''; threading.Thread(target=s.live,daemon=True).start()
    def live(s):
        while True:
            with s.k: s.m.run(.02); s.o+=s.m.ev; s.m.ev=[]
            time.sleep(.001)
    def write(s,b):
        with s.k: s.o+=[s.m.L.core_cmd(s.m.c,l).decode() for l in b.split(b'\n') if l]
    def readline(s):
        for _ in range(20):
            with s.k:
                if s.o: return (s.o.pop(0)+'\r\n').encode()
            time.sleep(.005)
        return b''
    def reset_input_buffer(s):
        with s.k: s.o=[]
sys.modules['serial']=types.SimpleNamespace(Serial=Port); m=shop.Usb('x'); bad=0
def ck(n,c): global bad; bad+=not c; print('ok  ' if c else 'FAIL',n)
ck('homes over USB',m.go('HOME',30)=='DONE'); ck('reads inputs',len(m.inputs())==5); m.go('MOVE Z500',30); ck('moves',abs(m.p.m.pos('Z')-500)<.1)
f=[False]; m.stop_wanted=lambda:f[0]; threading.Timer(.3,lambda:f.__setitem__(0,True)).start(); r=''
try: m.go('MOVE Z760',30)
except shop.Trouble as e: r=str(e)
z=m.p.m.pos('Z'); time.sleep(.2); ck('Stop from another thread halts it part way','early' in r and 501<z<755 and abs(m.p.m.pos('Z')-z)<.01); f[0]=False; ck('replies still line up afterwards',m.do('STATUS').startswith('OK READY') and m.go('MOVE X5',30)=='DONE')
m.p.m.power=False; time.sleep(.1); m.p.m.power=True; time.sleep(.05); m.do('RESET'); ck('old fault message is not taken for the next result',m.go('HOME',30)=='DONE'); sys.exit(bad>0)
