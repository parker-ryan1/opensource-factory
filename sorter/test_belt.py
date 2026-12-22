"""Checks the real belt firmware on a simulated motor, belt and encoder. python sorter/test_belt.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sim import Exe
R=[]
def ok(n,c,*a): R.append(bool(c)); print('PASS' if c else 'FAIL',n,*a)
class B:
    def __init__(s): s.e=Exe('belt_sim.exe'); s.p=0.; s.go(50)
    def go(s,ms,c=None):
        if c: s.e.send(c)
        s.p=float(s.e.tick(ms)[0]); return s.e.lines()
b=B(); r=b.go(3000,'GOTO 200'); ok('GOTO 200 lands within 0.2 mm',abs(b.p-200)<.2 and 'DONE' in r,round(b.p,2))
r=b.go(3000,'GOTO -50'); ok('GOTO runs backwards too',abs(b.p+50)<.5 and 'DONE' in r,round(b.p,2))
for i in range(20): b.go(1500,'MOVE 30')
ok('20 short moves do not build up error',abs(b.p-550)<2,round(b.p,2))
x=b.p; b.go(1000,'RUN 80'); b.go(500); y=b.p; b.go(500,'STATUS'); ok('RUN 80 holds about 80 mm/s',36<b.p-y<44,round((b.p-y)*2,1))
r=b.go(400,'STOP'); y=b.p; b.go(1000); ok('STOP stops it in under 0.4 s',abs(b.p-y)<.2)
b.go(100,'RUN 80'); r=b.go(3000); y=b.p; b.go(1000); ok('silent PC: belt stops itself',abs(b.p-y)<.2 and any('WARN' in q for q in r))
r=b.go(100,'RUN 500'); ok('too fast is refused',any(q.startswith('ERR') for q in r))
r=b.go(100,'RUN nan'); r+=b.go(100,'GOTO nan'); ok('nan is refused',sum(q.startswith('ERR') for q in r)==2,r)
r=b.go(100,'HELLO'); ok('nonsense is refused',any(q.startswith('ERR') for q in r))
b.go(100,'RUN 80'); b.e.send('_JAM'); r=b.go(1500); ok('jam is a fault',any('FAULT belt' in q for q in r)); r=b.go(50,'RUN 50'); ok('a fault blocks RUN',any(q.startswith('ERR') for q in r))
b.e.send('_FREE'); b.go(100,'RESET'); y=b.p; b.go(1500,'MOVE 50'); ok('RESET, then moves again',abs(b.p-y-50)<.6,round(b.p-y,2))
b.go(100,'RUN 80'); b.e.send('_ENC0'); r=b.go(300); y=b.p; b.go(500); ok('encoder unplugged is a fault and stops',any('encoder' in q for q in r) and abs(b.p-y)<.2)
b=B(); b.e.send('_POWER0'); r=b.go(1500,'MOVE 60'); ok('motor power cut by the E-stop is seen as a fault',any('FAULT' in q for q in r))
b=B(); bad=0
for i in range(300): bad+=any('FAULT' in q or 'WARN' in q for q in b.go(1000,'RUN 80'))
ok('24 m of steady running gives no false jam',bad==0 and b.p>23500,round(b.p/1000,1),'m'); b.e.send('_JAM'); r=b.go(300); ok('and a real jam after that is still caught within 0.3 s',any('FAULT' in q for q in r))
print(len(R),'checks',R.count(False),'failed'); sys.exit(R.count(False)>0)
