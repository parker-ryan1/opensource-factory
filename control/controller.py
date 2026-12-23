"""The factory controller's decisions. Works through one swap at a time: shelf to the bin lift, empty bin off the bench, full bin on, shelf home.
robot: ask(text)->reply, pause(seconds). lift: binlift.lift.Lift. The same class runs on the real machines (control/run.py) and in the simulation (control/sim.py)."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../binlift',H+'/../common/sim']
from shop import Trouble
FACE={'A':0,'B':2}                 # which way the shelf must face for the lift to reach that side
class Halt(Exception): pass
class Controller:
    def __init__(s,store,robot,lift,dock,wait):
        s.db,s.r,s.l,s.dock,s.wait=store,robot,lift,tuple(dock),tuple(wait); s.state='STOPPED'; s.why='press Start'; s.doing=''; s.ask_stop=False; s.pause_after=False; s.busy=False; lift.m.stop_wanted=lambda:s.ask_stop
        for j in store.q("SELECT * FROM job WHERE state='running'"): store.q("UPDATE job SET state='failed',note='the controller was restarted in the middle' WHERE id=?",j['id']); s.why='it was restarted in the middle of a job. Check where the shelf and bins really are, correct the list, then Start'
    def say(s,w): s.doing=w; s.db.say(w)
    def check(s):
        if s.ask_stop: raise Halt('stopped by you')
    # --- robot
    def status(s):
        r=s.r.ask('STATUS').split(); return dict(mode=r[1],x=int(r[2]),y=int(r[3]),h=int(r[4]),carrying='SHELF' in r,waiting='WAITING' in r,note=' '.join(r[r.index('NOTE')+1:]))
    def drive(s,c,limit=900):
        s.check(); r=s.r.ask(c)
        if r!='OK': raise Trouble(f'robot: {c}: {r}')
        t=0
        while True:
            s.r.pause(.25); t+=.25; q=s.status()
            if q['mode']=='FAULT': raise Trouble('robot: '+q['note'])
            if q['mode']=='IDLE': break
            if s.ask_stop: raise Halt('stopped by you')
            if t>limit: raise Trouble('robot: took too long, perhaps something is in its way')
        if c.split()[0] in('GO','PUT','FETCH') and((q['x'],q['y'])!=tuple(map(int,c.split()[1:3])) or q['carrying']!=(c[:5]=='FETCH')): raise Trouble(f'robot: {c} ended early: {q["note"]}')
    def cells(s):
        r=s.r.ask('MAP').split(); W=int(r[1]); return {(i%W,i//W):int(c)-1 for i,c in enumerate(r[3]) if c!='0'}          # cell -> facing
    # --- lift. The database is changed right after each real move, so it can be at most one move behind
    def take(s,place,p,c):
        s.check(); b=s.db.at(place)
        if not s.l.take(p,c): raise Trouble(f'{place} should hold bin {b["id"]} but is empty')
        s.db.move(b['id'],'TRAY'); return b
    def put(s,b,place,p,c): s.check(); s.l.put(p,c); s.db.move(b['id'],place)
    # --- one job
    def agree(s):
        """robot, lift and database must tell the same story before anything moves"""
        q=s.status()
        if q['mode']=='FAULT': raise Trouble('robot: '+q['note'])
        if q['x']<0: raise Trouble("robot doesn't know where it is: use HOME on its page")
        if q['carrying']: raise Trouble('robot is carrying a shelf: put it down first')
        m=set(s.cells()); d={tuple(map(int,r['at'].split(','))) for r in s.db.q('SELECT * FROM shelf')}
        if m!=d: raise Trouble(f'robot and database disagree about the shelves: {sorted(m^d)}')
        if s.l.holding or s.db.at('TRAY'): raise Trouble('there is a bin on the lift tray: put it back, then correct the list')
    def shelf_to(s,sh,cell,face=None): s.drive(f'PUT {cell[0]} {cell[1]}'+('' if face is None else f' {face}')); s.db.q('UPDATE shelf SET at=? WHERE id=?',f'{cell[0]},{cell[1]}',sh)
    def swap(s,slot,item,more=0):
        old=s.db.at(f'BENCH/{slot}'); q=old['qty'] if old else 0; spare=s.db.spare() if old else None; swap=old is not None and spare is None; src=s.db.source(item,max(more,q),swap) or s.db.source(item,q,swap)
        if not src: raise Trouble('no fuller bin in stock with a free place beside it')
        s.agree(); k,side,lv,co=src['place'].split('/'); sh=int(k[1:]); cell=tuple(map(int,s.db.one('SELECT at FROM shelf WHERE id=?',sh)['at'].split(',')))
        s.say(f'fetching shelf {sh}'); s.drive(f'FETCH {cell[0]} {cell[1]}'); s.say(f'taking shelf {sh} to the bin lift'); s.l.rest(); s.shelf_to(sh,s.dock,FACE[side]); s.check(); s.l.survey()
        def spot(pl): _,a,l,c=pl.split('/'); return int(l),int(c)
        if spare is not None:                                                                               # a bench place is free: the full bin comes first, so the bench is never without
            s.say(f'putting a full {item} bin in the free bench place'); b=s.take(src['place'],*spot(src['place'])); s.put(b,f'BENCH/{spare}','bench',spare); s.db.q('UPDATE slot SET item=? WHERE id=?',item,spare); s.db.q('UPDATE slot SET item=NULL WHERE id=?',slot)
            s.say(f'putting the old {item} bin away'); b=s.take(f'BENCH/{slot}','bench',slot); s.put(b,src['place'],*spot(src['place'])); s.l.rest()
        elif old:                                                                                             # the old bin goes to a free place on the same side; if there is none, the full one is parked in the free bench slot first
            free=[p for p in s.db.spots(sh) if p.split('/')[1]==side and not s.db.at(p)]
            if not free: raise Trouble(f'no free place on side {side} of shelf {sh} for the old bin')
            s.say(f'taking the old {item} bin off the bench'); b=s.take(f'BENCH/{slot}','bench',slot); s.put(b,free[0],*spot(free[0]))
        if spare is None: s.say(f'putting a full {item} bin on the bench'); b=s.take(src['place'],*spot(src['place'])); s.put(b,f'BENCH/{slot}','bench',slot); s.l.rest()
        home=tuple(map(int,s.db.one('SELECT home FROM shelf WHERE id=?',sh)['home'].split(','))); s.say(f'taking shelf {sh} home'); s.drive(f'FETCH {s.dock[0]} {s.dock[1]}'); s.shelf_to(sh,home); s.drive(f'GO {s.wait[0]} {s.wait[1]}')
    def stop_machines(s):
        for f in(lambda:s.r.ask('STOP'),lambda:s.l.m.ask('STOP')):
            try: f()
            except Exception as e: s.db.say(f'could not send STOP: {e}')
    def tick(s):
        """does the most urgent job, if there is one. Returns True if it did something"""
        if s.state!='RUNNING': return False
        n=s.db.next_slot()
        if not n: s.doing='waiting: nothing is running low'; return False
        s.db.q("INSERT INTO job(slot,item,state,made) VALUES(?,?,'running',?)",n['id'],n['item'],s.db.now()); j=s.db.one('SELECT MAX(id) id FROM job')['id']
        s.busy=True
        try: s.swap(n['id'],n['item'],n['more']); s.db.q("UPDATE job SET state='done',ended=? WHERE id=?",s.db.now(),j)
        except Exception as e:                                                                              # anything unexpected stops everything and waits for a person
            s.stop_machines(); s.state='STOPPED'; s.why='stopped by you' if s.ask_stop else str(e) if isinstance(e,(Trouble,Halt)) else f'unexpected {type(e).__name__}: {e}'; s.db.say('STOPPED: '+s.why); s.db.q("UPDATE job SET state='failed',note=? WHERE id=?",s.why,j)
        s.busy=False
        if s.pause_after and s.state=='RUNNING': s.state='STOPPED'; s.why='paused by you'
        return True
    def start(s):
        """checks that everything agrees before running"""
        s.ask_stop=s.pause_after=False
        try: s.agree()
        except Exception as e: s.why=str(e); return False
        s.state='RUNNING'; s.why=''; return True
