import sqlite3, json, hashlib, time, uuid, math
from contextlib import contextmanager
class Denied(ValueError): pass
def canon(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
def digest(v): return hashlib.sha256(canon(v).encode()).hexdigest()
class Engine:
    def __init__(self,path='agentassure.db'):
        self.path=path
        with self.tx() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS mandates(id TEXT PRIMARY KEY,org TEXT,agent TEXT,version TEXT,resource TEXT,operation TEXT,capacity INTEGER,currency TEXT NOT NULL,expires REAL NOT NULL,spent INTEGER DEFAULT 0,reserved INTEGER DEFAULT 0,epoch INTEGER DEFAULT 1,active INTEGER DEFAULT 1,fence INTEGER DEFAULT 1);
            CREATE TABLE IF NOT EXISTS approvals(id TEXT PRIMARY KEY,mid TEXT,hash TEXT,epoch INTEGER,expires REAL,approver TEXT);
            CREATE TABLE IF NOT EXISTS actions(id TEXT PRIMARY KEY,mid TEXT,hash TEXT,intent TEXT,status TEXT,amount INTEGER,receipt TEXT);
            CREATE TABLE IF NOT EXISTS action_context(id TEXT PRIMARY KEY,dispatch_epoch INTEGER,dispatched_at REAL,observation_source TEXT,observed_at REAL,provider_operation_id TEXT,finality_basis TEXT);
            CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT,body TEXT,prev TEXT,hash TEXT);
            """)
    @contextmanager
    def tx(self):
        c=sqlite3.connect(self.path,timeout=15,isolation_level=None);c.row_factory=sqlite3.Row
        try:
            c.execute('BEGIN IMMEDIATE');yield c;c.commit()
        except Exception: c.rollback();raise
        finally:c.close()
    def event(self,c,kind,data):
        row=c.execute('SELECT hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        prev=row[0] if row else 'GENESIS';body=canon({'kind':kind,'data':data,'time':time.time()})
        h=hashlib.sha256((prev+body).encode()).hexdigest()
        c.execute('INSERT INTO events(body,prev,hash) VALUES(?,?,?)',(body,prev,h))
    def mandate(self,org,agent,version,resource,operation,capacity,currency='INR',ttl=3600):
        if type(capacity)!=int or not 0<=capacity<=2**53-1:raise Denied('bounded integer capacity required')
        if any(type(v)!=str or not v or len(v)>256 for v in (org,agent,version,resource,operation)):raise Denied('invalid binding')
        if currency not in ('USD','GBP','EUR','CHF','INR'):raise Denied('unsupported currency')
        if type(ttl) not in (int,float) or not math.isfinite(ttl) or not 0<ttl<=86400:raise Denied('invalid mandate expiry')
        mid=uuid.uuid4().hex
        with self.tx() as c:
            c.execute('INSERT INTO mandates(id,org,agent,version,resource,operation,capacity,currency,expires) VALUES(?,?,?,?,?,?,?,?,?)',(mid,org,agent,version,resource,operation,capacity,currency,time.time()+ttl));self.event(c,'mandate',{'id':mid})
        return mid
    def check(self,m,i):
        required={'org','agent','version','resource','operation','amount','beneficiary','currency','nonce'}
        if set(i)!=required:raise Denied('exact intent schema required')
        if type(i['amount'])!=int or not 0<i['amount']<=2**53-1:raise Denied('positive integer amount required')
        if any(not isinstance(i[k],str) or not i[k] for k in required-{'amount'}):raise Denied('nonempty string fields required')
        if not m or not m['active']:raise Denied('inactive mandate')
        if m['expires']<=time.time():raise Denied('expired mandate')
        for k in ('org','agent','version','resource','operation','currency'):
            if m[k]!=i[k]:raise Denied('binding mismatch: '+k)
    def approve(self,mid,intent,approver,ttl=300):
        if type(approver)!=str or not approver or approver==intent.get('agent') or type(ttl) not in (int,float) or not math.isfinite(ttl) or not 0<ttl<=3600:raise Denied('invalid approver or expiry')
        aid=uuid.uuid4().hex
        with self.tx() as c:
            m=c.execute('SELECT * FROM mandates WHERE id=?',(mid,)).fetchone();self.check(m,intent)
            c.execute('INSERT INTO approvals VALUES(?,?,?,?,?,?)',(aid,mid,digest(intent),m['epoch'],time.time()+ttl,approver));self.event(c,'approval',{'id':aid,'intent':digest(intent)})
        return aid
    def dispatch(self,mid,intent,approval,opid,fence):
        if not isinstance(opid,str) or not opid:raise Denied('operation id required')
        with self.tx() as c:
            old=c.execute('SELECT * FROM actions WHERE id=?',(opid,)).fetchone()
            if old:
                if old['mid']!=mid or old['hash']!=digest(intent):raise Denied('operation id conflict')
                return dict(old)
            m=c.execute('SELECT * FROM mandates WHERE id=?',(mid,)).fetchone();self.check(m,intent)
            if type(fence)!=int or m['fence']!=fence:raise Denied('stale fence')
            a=c.execute('SELECT * FROM approvals WHERE id=?',(approval,)).fetchone()
            if not a or a['mid']!=mid or a['hash']!=digest(intent) or a['epoch']!=m['epoch'] or a['expires']<=time.time():raise Denied('invalid approval')
            # A single approved intent can create only one logical operation.
            if c.execute('SELECT 1 FROM actions WHERE mid=? AND hash=?',(mid,digest(intent))).fetchone():raise Denied('intent already dispatched')
            n=intent['amount']
            if m['spent']+m['reserved']+n>m['capacity']:raise Denied('insufficient capacity')
            c.execute('UPDATE mandates SET reserved=reserved+? WHERE id=?',(n,mid))
            c.execute('INSERT INTO action_context VALUES(?,?,?,?,?,?,?)',(opid,m['epoch'],time.time(),'simulated_adapter',time.time(),None,'unresolved'))
            # This prototype dispatches only to an in-process simulated adapter.
            c.execute('INSERT INTO actions VALUES(?,?,?,?,?,?,?)',(opid,mid,digest(intent),canon(intent),'UNKNOWN',n,None));self.event(c,'simulated_dispatch',{'id':opid,'intent':digest(intent)})
            return dict(c.execute('SELECT * FROM actions WHERE id=?',(opid,)).fetchone())
    def reconcile(self,opid,outcome,receipt,observation_source="local_operator",provider_operation_id=None,finality_basis="operator_assertion"):
        if observation_source not in ("local_operator","simulated_adapter") or finality_basis not in ("operator_assertion","simulated_confirmation") or (provider_operation_id is not None and (type(provider_operation_id)!=str or not provider_operation_id or len(provider_operation_id)>256)):raise Denied("unsupported observation provenance")
        if outcome not in ('CONFIRMED','FAILED') or type(receipt)!=str or not receipt or len(receipt)>1024:raise Denied('verified outcome and receipt required')
        with self.tx() as c:
            a=c.execute('SELECT * FROM actions WHERE id=?',(opid,)).fetchone()
            if not a:raise Denied('unknown operation')
            if a['status']!='UNKNOWN':
                if a['status']!=outcome or a['receipt']!=receipt:raise Denied('terminal observation conflict')
                return dict(a)
            c.execute('UPDATE mandates SET reserved=reserved-?,spent=spent+? WHERE id=?',(a['amount'],a['amount'] if outcome=='CONFIRMED' else 0,a['mid']))
            c.execute('UPDATE action_context SET observation_source=?,observed_at=?,provider_operation_id=?,finality_basis=? WHERE id=?',(observation_source,time.time(),provider_operation_id,finality_basis,opid));
            c.execute('UPDATE actions SET status=?,receipt=? WHERE id=?',(outcome,receipt,opid));self.event(c,'reconcile',{'id':opid,'outcome':outcome,'receipt':receipt})
            return dict(c.execute('SELECT * FROM actions WHERE id=?',(opid,)).fetchone())
    def rotate(self,mid,version=None,revoke=False):
        if type(revoke)!=bool or (version is not None and (type(version)!=str or not version)):raise Denied('invalid rotation')
        with self.tx() as c:
            m=c.execute('SELECT * FROM mandates WHERE id=?',(mid,)).fetchone()
            if not m:raise Denied('unknown mandate')
            c.execute('UPDATE mandates SET version=?,epoch=epoch+1,fence=fence+1,active=? WHERE id=?',(version or m['version'],0 if revoke else m['active'],mid));self.event(c,'rotate',{'id':mid,'revoked':revoke})
    def snapshot(self):
        with self.tx() as c:return {t:[dict(x) for x in c.execute('SELECT * FROM '+t+(' ORDER BY seq' if t=='events' else ' ORDER BY id'))] for t in ('mandates','actions','events','action_context')}
    def verify(self):
        prev='GENESIS'
        for seq,e in enumerate(self.snapshot()['events'],1):
            if e['seq']!=seq:return False
            if e['prev']!=prev or hashlib.sha256((prev+e['body']).encode()).hexdigest()!=e['hash']:return False
            prev=e['hash']
        return True
