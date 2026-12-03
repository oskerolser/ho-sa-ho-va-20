import sqlite3, uuid, unicodedata
from contextlib import contextmanager
from datetime import datetime, timezone
TARGETS=[str(i) for i in range(20,0,-1)]+['Bull']
def now():return datetime.now(timezone.utc).isoformat(timespec='microseconds')
def uid():return str(uuid.uuid4())
class Store:
    def __init__(self, url='', local=None):
        self.url=url; self.local=local
        if not url and not local: raise ValueError('Database må konfigureres')
        if local:
            with self.conn() as c:
                c.executescript('''create table if not exists players(id text primary key,name text not null,name_key text not null unique); create table if not exists sessions(id text primary key,player_id text not null references players(id),target text not null,mode text not null,throws text not null,at text not null,group_id text not null); create table if not exists goals(id text primary key,player_id text not null references players(id),target text not null,kind text not null,amount integer not null,period text not null,created text not null,archived integer not null default 0);''')
    @contextmanager
    def conn(self):
        if self.local:
            c=sqlite3.connect(self.local,timeout=15); c.row_factory=sqlite3.Row; c.execute('pragma foreign_keys=on')
        else:
            import psycopg
            from psycopg.rows import dict_row
            c=psycopg.connect(self.url,sslmode='require',connect_timeout=10,row_factory=dict_row)
        try:
            with c: yield c
        finally:c.close()
    def q(self,c,sql,args=()):
        if self.local:sql=sql.replace('ho20.','').replace('%s','?')
        return c.execute(sql,args)
    def players(self):
        with self.conn() as c:return [dict(x) for x in self.q(c,'select * from ho20.players order by name_key')]
    def add_player(self,name):
        name=unicodedata.normalize('NFKC',name).strip(); key=name.casefold()
        if not 1<=len(name)<=32 or any(unicodedata.category(ch).startswith('C') for ch in name):raise ValueError('Bruk 1–32 vanlige tegn.')
        with self.conn() as c:
            self.q(c,'insert into ho20.players (id,name,name_key) values (%s,%s,%s) on conflict(name_key) do nothing',(uid(),name,key))
            return dict(self.q(c,'select * from ho20.players where name_key=%s',(key,)).fetchone())
    def sessions(self):
        with self.conn() as c:return [dict(x) for x in self.q(c,'select * from ho20.sessions order by at,id')]
    def save(self,rows):
        if not rows:raise ValueError('Ingen kast å lagre.')
        keys=('id','player_id','target','mode','throws','at','group_id')
        if len({r['player_id'] for r in rows})!=len(rows):raise ValueError('Duplisert spiller i økt.')
        with self.conn() as c:
            for r in rows:
                s=r['throws']
                if r['target'] not in TARGETS or r['mode'] not in ('test','free') or not 1<=len(s)<=2000 or set(s)-{'0','1'} or (r['mode']=='test' and len(s)!=100):raise ValueError('Ugyldig kastlogg/test.')
                values=tuple(r[k] for k in keys)
                self.q(c,'insert into ho20.sessions (id,player_id,target,mode,throws,at,group_id) values (%s,%s,%s,%s,%s,%s,%s) on conflict(id) do nothing',values)
                old=self.q(c,'select * from ho20.sessions where id=%s',(r['id'],)).fetchone()
                if tuple(old[k] for k in keys)!=values:raise ValueError('Økt-ID finnes med annet innhold; ingenting nytt ble lagret.')
    def goals(self,player):
        with self.conn() as c:return [dict(x) for x in self.q(c,'select * from ho20.goals where player_id=%s and archived=0 order by created,id',(player,))]
    def add_goal(self,p,t,k,a,period):
        limits={'streak':2000,'percent':100,'darts':1000000,'tests':10000,'rating':1000}
        if t not in TARGETS or k not in limits or not 1<=a<=limits[k] or period not in ('all','week','month') or (k=='rating' and period!='all'):raise ValueError('Ugyldig mål.')
        with self.conn() as c:self.q(c,'insert into ho20.goals (id,player_id,target,kind,amount,period,created) values (%s,%s,%s,%s,%s,%s,%s)',(uid(),p,t,k,a,period,now()))
    def archive(self,p,g):
        with self.conn() as c:self.q(c,'update ho20.goals set archived=1 where id=%s and player_id=%s',(g,p))
