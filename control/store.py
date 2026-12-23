"""Stock, bins, bench and jobs, kept in one SQLite file so nothing is forgotten when the power goes.
A bin is always in exactly one place: 'S2/A/1/0' (shelf 2, side A, level 1, column 0), 'BENCH/1', 'TRAY', or 'OUT' (taken away by a person)."""
import sqlite3,time,threading
SIDES='AB'
class Store:
    def __init__(s,path=':memory:'):
        s.lock=threading.RLock(); s.db=sqlite3.connect(path,check_same_thread=False,isolation_level=None); s.db.row_factory=sqlite3.Row; s.db.execute('PRAGMA journal_mode=WAL')
        s.db.executescript('''CREATE TABLE IF NOT EXISTS item(id TEXT PRIMARY KEY,name TEXT NOT NULL,low INTEGER NOT NULL DEFAULT 5 CHECK(low>=0));
CREATE TABLE IF NOT EXISTS bin(id INTEGER PRIMARY KEY,item TEXT REFERENCES item(id),qty INTEGER NOT NULL DEFAULT 0 CHECK(qty>=0),place TEXT NOT NULL,since REAL NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS one_bin ON bin(place) WHERE place<>'OUT';
CREATE TABLE IF NOT EXISTS shelf(id INTEGER PRIMARY KEY,home TEXT NOT NULL,at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS slot(id INTEGER PRIMARY KEY,item TEXT REFERENCES item(id));
CREATE TABLE IF NOT EXISTS job(id INTEGER PRIMARY KEY,slot INTEGER,item TEXT,state TEXT NOT NULL,note TEXT NOT NULL DEFAULT '',made REAL,ended REAL);
CREATE TABLE IF NOT EXISTS log(t REAL,what TEXT);''')
    def q(s,sql,*a):
        with s.lock: return [dict(r) for r in s.db.execute(sql,a)]
    def one(s,sql,*a): r=s.q(sql,*a); return r[0] if r else None
    def say(s,w): s.q('INSERT INTO log VALUES(?,?)',time.time(),w)
    def move(s,b,place): s.q('UPDATE bin SET place=?,since=? WHERE id=?',place,time.time(),b); s.say(f'bin {b} -> {place}')
    def at(s,place): return s.one('SELECT * FROM bin WHERE place=?',place)
    def use(s,item,n):
        """parts used at the bench. Refuses to go below zero, because then the count was wrong"""
        with s.lock:
            b=s.one("SELECT * FROM bin WHERE item=? AND place LIKE 'BENCH/%'",item)
            if n<1 or not b or b['qty']<n: return False
            s.q('UPDATE bin SET qty=qty-? WHERE id=?',n,b['id']); return True
    def count(s,b,n): s.q('UPDATE bin SET qty=? WHERE id=?',n,b); s.say(f'bin {b} counted: {n}')
    def total(s): return {r['item']:r['n'] for r in s.q("SELECT item,SUM(qty) n FROM bin WHERE item IS NOT NULL AND place<>'OUT' GROUP BY item")}
    def spots(s,sh): return [f'S{sh}/{a}/{l}/{c}' for a in SIDES for l in(0,1) for c in(0,1,2)]
    def next_slot(s):
        """the bench slot that most needs a fresh bin, when a fuller one is in stock and no job for it is open"""
        for r in s.q("""SELECT slot.id,slot.item,COALESCE(b.qty,0) qty,item.low FROM slot JOIN item ON item.id=slot.item LEFT JOIN bin b ON b.place='BENCH/'||slot.id
            WHERE COALESCE(b.qty,0)<=item.low AND NOT EXISTS(SELECT 1 FROM job WHERE slot=slot.id AND state IN('open','running')) ORDER BY COALESCE(b.qty,0)*1.0/(item.low+1),slot.id"""):
            if s.source(r['item'],r['qty'],s.at(f"BENCH/{r['id']}") is not None): return r
    def source(s,item,more,swap=True):
        """oldest fuller bin in stock. When an old bin has to come back, only sides with a free place count"""
        for b in s.q("SELECT * FROM bin WHERE item=? AND qty>? AND place LIKE 'S%' ORDER BY since,id",item,more):
            k,a,_,_=b['place'].split('/')
            if not swap or any(p.split('/')[1]==a and not s.at(p) for p in s.spots(int(k[1:]))): return b
