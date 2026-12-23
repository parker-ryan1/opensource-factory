"""Stock, bins, bench and jobs, kept in one SQLite file so nothing is forgotten when the power goes.
A bin is always in exactly one place: 'S2/A/1/0' (shelf 2, side A, level 1, column 0), 'BENCH/1', 'TRAY', or 'OUT' (taken away by a person)."""
import sqlite3,time,threading
SIDES='AB'
class Store:
    def __init__(s,path=':memory:'):
        s.now=time.time; s.learn=True; s.lock=threading.RLock(); s.db=sqlite3.connect(path,check_same_thread=False,isolation_level=None); s.db.row_factory=sqlite3.Row; s.db.execute('PRAGMA journal_mode=WAL')
        s.db.executescript('''CREATE TABLE IF NOT EXISTS item(id TEXT PRIMARY KEY,name TEXT NOT NULL,low INTEGER NOT NULL DEFAULT 5 CHECK(low>=0));
CREATE TABLE IF NOT EXISTS bin(id INTEGER PRIMARY KEY,item TEXT REFERENCES item(id),qty INTEGER NOT NULL DEFAULT 0 CHECK(qty>=0),place TEXT NOT NULL,since REAL NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS one_bin ON bin(place) WHERE place<>'OUT';
CREATE TABLE IF NOT EXISTS shelf(id INTEGER PRIMARY KEY,home TEXT NOT NULL,at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS slot(id INTEGER PRIMARY KEY,item TEXT REFERENCES item(id));
CREATE TABLE IF NOT EXISTS job(id INTEGER PRIMARY KEY,slot INTEGER,item TEXT,state TEXT NOT NULL,note TEXT NOT NULL DEFAULT '',made REAL,ended REAL);
CREATE TABLE IF NOT EXISTS log(t REAL,what TEXT);
CREATE TABLE IF NOT EXISTS used(t REAL,item TEXT,n INTEGER);''')
    def q(s,sql,*a):
        with s.lock: return [dict(r) for r in s.db.execute(sql,a)]
    def one(s,sql,*a): r=s.q(sql,*a); return r[0] if r else None
    def say(s,w): s.q('INSERT INTO log VALUES(?,?)',time.time(),w)
    def move(s,b,place): s.q('UPDATE bin SET place=?,since=? WHERE id=?',place,time.time(),b); s.say(f'bin {b} -> {place}')
    def at(s,place): return s.one('SELECT * FROM bin WHERE place=?',place)
    def use(s,item,n):
        """parts used at the bench. Refuses to go below zero, because then the count was wrong"""
        with s.lock:
            b=s.one("SELECT * FROM bin WHERE item=? AND place LIKE 'BENCH/%' ORDER BY qty<?,qty",item,n)
            if n<1 or not b or b['qty']<n: return False
            s.q('UPDATE bin SET qty=qty-? WHERE id=?',n,b['id']); s.q('INSERT INTO used VALUES(?,?,?)',s.now(),item,n); return True
    def count(s,b,n): s.q('UPDATE bin SET qty=? WHERE id=?',n,b); s.say(f'bin {b} counted: {n}')
    def total(s): return {r['item']:r['n'] for r in s.q("SELECT item,SUM(qty) n FROM bin WHERE item IS NOT NULL AND place<>'OUT' GROUP BY item")}
    def spots(s,sh): return [f'S{sh}/{a}/{l}/{c}' for a in SIDES for l in(0,1) for c in(0,1,2)]
    def level(s,item,low):
        """when to fetch a fresh bin: the level set by hand, or what will be used while the machines are busy with up to three swaps, plus a margin, whichever is more"""
        t=s.now(); r=s.one('SELECT COUNT(*) k,SUM(n) n,MIN(t) a,SUM(n*n) q FROM used WHERE item=? AND t>?',item,t-7200)
        if r['k']<5 or not s.learn or not s.one('SELECT 1 FROM slot WHERE item IS NULL'): return low         # swapping early only helps when a bench place is free: otherwise it just means more swaps
        d=s.one("SELECT AVG(ended-made) d FROM (SELECT ended,made FROM job WHERE state='done' ORDER BY id DESC LIMIT 10)")['d'] or 420; k=(3*max(180,min(d,900)))/max(600,t-r['a']); return max(low,round(r['n']*k+1.6*(r['q']*k)**.5))
    def spare(s): r=s.one("SELECT id FROM slot WHERE item IS NULL AND NOT EXISTS(SELECT 1 FROM bin WHERE place='BENCH/'||slot.id) ORDER BY id"); return r['id'] if r else None          # a bench place kept free
    def next_slot(s):
        """the bench slot that most needs a fresh bin, when a fuller one is in stock and no job for it is open"""
        L=s.q("""SELECT slot.id,slot.item,COALESCE(b.qty,0) qty,item.low FROM slot JOIN item ON item.id=slot.item LEFT JOIN bin b ON b.place='BENCH/'||slot.id
            WHERE NOT EXISTS(SELECT 1 FROM job WHERE slot=slot.id AND state IN('open','running')) ORDER BY slot.id"""); L=[(r['qty']/(s.level(r['item'],r['low'])+1),r) for r in L]
        for f,r in sorted(L,key=lambda x:x[0]):
            more=r['qty'] if r['qty']<=r['low'] else max(2*r['qty'],s.level(r['item'],r['low']))              # an early swap is only worth it for a much fuller bin
            if f<1 and s.source(r['item'],more,s.at(f"BENCH/{r['id']}") is not None and s.spare() is None): return dict(r,more=more)
    def source(s,item,more,swap=True):
        """oldest fuller bin in stock. When an old bin has to come back, only sides with a free place count"""
        for b in s.q("SELECT * FROM bin WHERE item=? AND qty>? AND place LIKE 'S%' ORDER BY since,id",item,more):
            k,a,_,_=b['place'].split('/')
            if not swap or any(p.split('/')[1]==a and not s.at(p) for p in s.spots(int(k[1:]))): return b
