"""Factory controller: stock, bench and machines on one page. python control/run.py --robot COM5 --lift COM6      then open http://127.0.0.1:8300
--demo runs it on the simulated workshop instead of real machines. --db FILE keeps the stock list somewhere else.
Needs: pip install pyserial (not for --demo). The page answers only on this computer."""
import argparse,json,os,sys,threading,time; from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../binlift',H+'/../common/sim']; from controller import Controller; from store import Store
class SerialRobot:
    def __init__(s,port): import serial; s.p=serial.Serial(port,115200,timeout=2); time.sleep(4); s.p.reset_input_buffer(); s.k=threading.Lock()
    def ask(s,c):
        with s.k:
            s.p.write((c+'\n').encode()); e=time.time()+3
            while time.time()<e:
                l=s.p.readline().decode(errors='replace').strip()
                if l.startswith(('OK','ERR')): return l
        raise RuntimeError('robot does not answer')
    def pause(s,t): time.sleep(t)
class Do:
    """every button on the page. Text and numbers from the page are checked here"""
    def __init__(s,c): s.c,s.db=c,c.db
    def still(s):
        if s.c.state=='RUNNING': raise ValueError('press Pause or Stop first')
    def start(s): s.wake=True
    def pause(s): s.c.pause_after=True; s.c.state='STOPPED' if s.c.state=='RUNNING' and s.c.doing.startswith('waiting') else s.c.state
    def stop(s):
        s.c.ask_stop=True                                    # the main loop sees this within a quarter of a second and stops the machines
        if not s.c.busy: s.c.state='STOPPED'; s.c.why='stopped by you'
    def count(s,bin,qty): s.need(bin); s.db.count(int(bin),s.num(qty))
    def use(s,item,qty):
        if not s.db.use(str(item),s.num(qty)): raise ValueError('not that many in the bench bin: count it')
    def low(s,item,qty): s.db.q('UPDATE item SET low=? WHERE id=?',s.num(qty),str(item))
    def item(s,id,name):
        if not(str(id).strip() and str(name).strip()) or len(str(id))>20 or len(str(name))>60: raise ValueError('give a short code and a name')
        s.db.q('INSERT INTO item(id,name) VALUES(?,?)',str(id).strip(),str(name).strip())
    def bin(s,item,qty,place):
        s.still(); s.place(place)
        if not s.db.one('SELECT 1 FROM item WHERE id=?',item): raise ValueError('no such item')
        s.db.q('INSERT INTO bin(item,qty,place,since) VALUES(?,?,?,?)',item,s.num(qty),place,time.time())
    def moved(s,bin,place): s.still(); s.need(bin); s.place(place); s.db.move(int(bin),place)
    def slot(s,slot,item):
        s.still()
        item=str(item or '').strip() or None                    # nothing: keep this place free
        if int(slot) not in(0,1,2) or item and not s.db.one('SELECT 1 FROM item WHERE id=?',item): raise ValueError('no such slot or item')
        s.db.q('INSERT INTO slot VALUES(?,?) ON CONFLICT(id) DO UPDATE SET item=excluded.item',int(slot),item)
    def shelf(s,id,cell):
        s.still(); x,y=map(int,str(cell).split(',')); s.db.q('INSERT INTO shelf VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET home=excluded.home,at=excluded.at',int(id),f'{x},{y}',f'{x},{y}')
    def num(s,v):
        v=int(v)
        if not 0<=v<=100000: raise ValueError('number out of range')
        return v
    def need(s,b):
        if not s.db.one('SELECT 1 FROM bin WHERE id=?',int(b)): raise ValueError('no such bin')
    def place(s,p):
        ok=p=='OUT' or p in('BENCH/0','BENCH/1','BENCH/2') or any(p in s.db.spots(r['id']) for r in s.db.q('SELECT id FROM shelf'))
        if not ok: raise ValueError('no such place')
        if p!='OUT' and s.db.at(p): raise ValueError('there is already a bin there')
BUTTONS=('start','pause','stop','count','use','low','item','bin','moved','slot','shelf')
def state(c): d=c.db; return dict(state=c.state,why=c.why,doing=c.doing,items=d.q('SELECT * FROM item ORDER BY id'),total=d.total(),bins=d.q("SELECT id,item,qty,place FROM bin WHERE place<>'OUT' ORDER BY place"),slots=d.q('SELECT * FROM slot ORDER BY id'),shelves=d.q('SELECT * FROM shelf ORDER BY id'),jobs=d.q('SELECT * FROM job ORDER BY id DESC LIMIT 8'))
def serve(c,port):
    do=Do(c); do.wake=False
    class Web(BaseHTTPRequestHandler):
        def log_message(s,*a): pass
        def send(s,k,b,t='application/json'):
            b=b if isinstance(b,bytes) else json.dumps(b).encode(); s.send_response(k); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.send_header('X-Frame-Options','DENY'); s.end_headers(); s.wfile.write(b)
        def host(s): return s.headers.get('Host','') in(f'127.0.0.1:{port}',f'localhost:{port}')           # stops other web pages from reaching it through a made-up name
        def do_GET(s):
            if not s.host(): return s.send(403,{})
            if s.path=='/': return s.send(200,open(H+'/page.html','rb').read(),'text/html; charset=utf-8')
            s.send(200,state(c)) if s.path=='/state' else s.send(404,{})
        def do_POST(s):
            if not s.host() or s.headers.get('X-Factory')!='1': return s.send(403,{'error':'not allowed'})           # another site cannot add this header
            try:
                n=int(s.headers.get('Content-Length',0)); a=json.loads(s.rfile.read(n)) if 0<n<4000 else {}; k=a.pop('do','')
                if k not in BUTTONS: raise ValueError('unknown button')
                getattr(do,k)(**a); s.send(200,{'ok':True})
            except(ValueError,TypeError,KeyError) as e: s.send(400,{'error':str(e)})
            except Exception as e: s.send(400,{'error':'already exists' if 'UNIQUE' in str(e) else type(e).__name__})
    w=ThreadingHTTPServer(('127.0.0.1',port),Web); threading.Thread(target=w.serve_forever,daemon=True).start(); return w,do
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__); a.add_argument('--robot'); a.add_argument('--lift'); a.add_argument('--db',default=H+'/factory.db'); a.add_argument('--port',type=int,default=8300); a.add_argument('--dock',default='5,1'); a.add_argument('--wait',default='3,1'); a.add_argument('--demo',action='store_true'); a.add_argument('--speed',type=float,default=20); a=a.parse_args(); idle=lambda:time.sleep(1)
    if a.demo:
        import sim; s=sim.Shop(3); c=s.c; late=[s.t,time.time()]
        def slow(q):                                         # hold the pretend workshop to --speed times real time, so there is something to watch
            d=(q.t-late[0])/a.speed-(time.time()-late[1])
            if d>.02: time.sleep(min(d,.5))
        s.hook=slow; idle=lambda:s.later(2)
    else:
        if not(a.robot and a.lift): sys.exit(__doc__)
        from lift import Lift; from shop import Usb
        l=Lift(Usb(a.lift)); time.sleep(2); l.holding=l.m.inputs()[1]; c=Controller(Store(a.db),SerialRobot(a.robot),l,map(int,a.dock.split(',')),map(int,a.wait.split(',')))
    w,do=serve(c,a.port); print(f'Open http://127.0.0.1:{a.port}',flush=True)
    while True:
        if do.wake:
            do.wake=False
            if c.state!='RUNNING':
                if not a.demo and 'HOME first' in c.l.m.ask('MOVE X0'): c.l.home(); c.l.rest()
                c.start()
        if not c.tick(): idle()
