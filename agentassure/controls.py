"""Inspectable controls: caps, shared authority, deny entries, checkpoints.
Local reference only; no remote-attestation, custody or non-bypass claim.
"""
import math,time,uuid
from .core import Engine,Denied

class GovernedEngine(Engine):
 def __init__(self,path='agentassure.db'):
  super().__init__(path)
  with self.tx() as c:c.executescript('''
  CREATE TABLE IF NOT EXISTS authority_groups(id TEXT PRIMARY KEY,org TEXT,capacity INTEGER,currency TEXT,spent INTEGER DEFAULT 0,reserved INTEGER DEFAULT 0,active INTEGER DEFAULT 1);
  CREATE TABLE IF NOT EXISTS mandate_controls(mid TEXT PRIMARY KEY,group_id TEXT,per_action_cap INTEGER,window_seconds INTEGER,window_cap INTEGER,credential_handle TEXT);
  CREATE TABLE IF NOT EXISTS credential_handles(handle TEXT PRIMARY KEY,provider TEXT,enabled INTEGER DEFAULT 1,created_at REAL);
  CREATE TABLE IF NOT EXISTS deny_entries(id TEXT PRIMARY KEY,scope TEXT,value TEXT,reason TEXT,source TEXT,created_at REAL,expires_at REAL,status TEXT,appeal TEXT);
  CREATE TABLE IF NOT EXISTS staged_relaxations(id TEXT PRIMARY KEY,mid TEXT,field TEXT,new_value INTEGER,proposed_by TEXT,approved_by TEXT,not_before REAL,status TEXT);
  CREATE TABLE IF NOT EXISTS checkpoints(approval_id TEXT PRIMARY KEY,role TEXT,principal TEXT);
  CREATE TABLE IF NOT EXISTS group_operations(opid TEXT PRIMARY KEY,group_id TEXT,amount INTEGER,reconciled INTEGER DEFAULT 0);''')
 @staticmethod
 def _bounded(v,name):
  if type(v) is not int or not 0<v<=2**53-1:raise Denied('positive bounded integer '+name+' required')
 def register_credential_handle(self,handle,provider='simulated'):
  if not all(isinstance(x,str) and 0<len(x)<=128 for x in (handle,provider)):raise Denied('invalid credential handle')
  with self.tx() as c:c.execute('INSERT INTO credential_handles VALUES(?,?,1,?)',(handle,provider,time.time()));self.event(c,'credential_handle_registered',{'handle':handle,'provider':provider})
  return handle
 def authority_group(self,org,capacity,currency='USD'):
  self._bounded(capacity,'group capacity')
  if not isinstance(org,str) or not org or currency not in ('USD','GBP','EUR','CHF','INR'):raise Denied('invalid authority group')
  gid=uuid.uuid4().hex
  with self.tx() as c:c.execute('INSERT INTO authority_groups(id,org,capacity,currency) VALUES(?,?,?,?)',(gid,org,capacity,currency));self.event(c,'authority_group',{'id':gid,'org':org})
  return gid
 def governed_mandate(self,org,agent,version,resource,operation,capacity,group_id,credential_handle,per_action_cap,window_seconds=3600,window_cap=None,currency='USD',ttl=3600):
  self._bounded(per_action_cap,'per-action cap');self._bounded(window_seconds,'window');window_cap=capacity if window_cap is None else window_cap;self._bounded(window_cap,'window cap')
  with self.tx() as c:
   g=c.execute('SELECT * FROM authority_groups WHERE id=?',(group_id,)).fetchone();k=c.execute('SELECT * FROM credential_handles WHERE handle=?',(credential_handle,)).fetchone()
   if not g or not g['active'] or g['org']!=org or g['currency']!=currency:raise Denied('invalid authority group')
   if not k or not k['enabled']:raise Denied('inactive credential handle')
  mid=super().mandate(org,agent,version,resource,operation,capacity,currency,ttl)
  with self.tx() as c:c.execute('INSERT INTO mandate_controls VALUES(?,?,?,?,?,?)',(mid,group_id,per_action_cap,window_seconds,window_cap,credential_handle));self.event(c,'mandate_controls',{'id':mid,'group':group_id})
  return mid
 def approve(self,mid,intent,approver,ttl=300,role='human_reviewer',principal=None):
  if role not in ('human_reviewer','independent_service'):raise Denied('independent checkpoint role required')
  principal=approver if principal is None else principal
  if principal==intent.get('agent'):raise Denied('requesting principal cannot approve')
  aid=super().approve(mid,intent,approver,ttl)
  with self.tx() as c:c.execute('INSERT INTO checkpoints VALUES(?,?,?)',(aid,role,principal));self.event(c,'checkpoint',{'approval':aid,'role':role})
  return aid
 def add_deny_entry(self,scope,value,reason,source,ttl=86400):
  if scope not in ('beneficiary','resource','agent'):raise Denied('unsupported deny scope')
  if any(not isinstance(x,str) or not x or len(x)>256 for x in (value,reason,source)):raise Denied('invalid deny entry')
  if type(ttl) not in (int,float) or isinstance(ttl,bool) or not math.isfinite(ttl) or not 0<ttl<=31536000:raise Denied('invalid deny expiry')
  eid=uuid.uuid4().hex;now=time.time()
  with self.tx() as c:c.execute('INSERT INTO deny_entries VALUES(?,?,?,?,?,?,?,?,NULL)',(eid,scope,value,reason,source,now,now+ttl,'ACTIVE'));self.event(c,'deny_entry',{'id':eid,'scope':scope,'source':source})
  return eid
 def appeal_deny_entry(self,eid,appeal):
  if not isinstance(appeal,str) or not appeal or len(appeal)>1024:raise Denied('appeal required')
  with self.tx() as c:
   if not c.execute('SELECT 1 FROM deny_entries WHERE id=?',(eid,)).fetchone():raise Denied('unknown deny entry')
   c.execute("UPDATE deny_entries SET status='UNDER_REVIEW',appeal=? WHERE id=?",(appeal,eid));self.event(c,'deny_appeal',{'id':eid})
 def resolve_deny_entry(self,eid,keep,reviewer):
  if type(keep) is not bool or not isinstance(reviewer,str) or not reviewer:raise Denied('review decision required')
  with self.tx() as c:
   row=c.execute('SELECT * FROM deny_entries WHERE id=?',(eid,)).fetchone()
   if not row or row['status']!='UNDER_REVIEW':raise Denied('entry not under review')
   status='ACTIVE' if keep else 'REVOKED';c.execute('UPDATE deny_entries SET status=? WHERE id=?',(status,eid));self.event(c,'deny_resolution',{'id':eid,'status':status,'reviewer':reviewer})
 def _checks(self,c,mid,i,approval):
  x=c.execute('SELECT * FROM mandate_controls WHERE mid=?',(mid,)).fetchone()
  if not x:raise Denied('governed mandate required')
  if not c.execute('SELECT 1 FROM checkpoints WHERE approval_id=?',(approval,)).fetchone():raise Denied('independent checkpoint required')
  key=c.execute('SELECT * FROM credential_handles WHERE handle=?',(x['credential_handle'],)).fetchone()
  if not key or not key['enabled']:raise Denied('credential handle disabled')
  now=time.time()
  for scope,value in (('beneficiary',i['beneficiary']),('resource',i['resource']),('agent',i['agent'])):
   if c.execute("SELECT 1 FROM deny_entries WHERE scope=? AND value=? AND status='ACTIVE' AND expires_at>?",(scope,value,now)).fetchone():raise Denied('active deny entry: '+scope)
  if i['amount']>x['per_action_cap']:raise Denied('per-action cap exceeded')
  recent=c.execute("SELECT COALESCE(SUM(a.amount),0) FROM actions a JOIN action_context z ON z.id=a.id WHERE a.mid=? AND a.status!='FAILED' AND z.dispatched_at>=?",(mid,now-x['window_seconds'])).fetchone()[0]
  if recent+i['amount']>x['window_cap']:raise Denied('rolling window cap exceeded')
  g=c.execute('SELECT * FROM authority_groups WHERE id=?',(x['group_id'],)).fetchone()
  if not g or not g['active'] or g['spent']+g['reserved']+i['amount']>g['capacity']:raise Denied('group capacity exceeded')
  return x
 def dispatch(self,mid,intent,approval,opid,fence):
  with self.tx() as c:
   old=c.execute('SELECT * FROM actions WHERE id=?',(opid,)).fetchone()
   if old:
    # The base engine performs the operation-id and exact-intent conflict check.
    pass
   else:
    x=self._checks(c,mid,intent,approval)
    c.execute('INSERT INTO group_operations VALUES(?,?,?,0)',(opid,x['group_id'],intent['amount']))
    c.execute('UPDATE authority_groups SET reserved=reserved+? WHERE id=?',(intent['amount'],x['group_id']))
    self.event(c,'group_reservation',{'id':opid,'group':x['group_id']})
  if old:return super().dispatch(mid,intent,approval,opid,fence)
  try:return super().dispatch(mid,intent,approval,opid,fence)
  except Exception:
   # Release the pre-reservation when the underlying exact-intent gate rejects.
   with self.tx() as c:
    link=c.execute('SELECT * FROM group_operations WHERE opid=?',(opid,)).fetchone()
    if link:
     c.execute('UPDATE authority_groups SET reserved=reserved-? WHERE id=?',(link['amount'],link['group_id']))
     c.execute('DELETE FROM group_operations WHERE opid=?',(opid,))
   raise
 def reconcile(self,opid,outcome,receipt,**kwargs):
  with self.tx() as c:link=c.execute('SELECT * FROM group_operations WHERE opid=?',(opid,)).fetchone()
  result=super().reconcile(opid,outcome,receipt,**kwargs)
  if link and not link['reconciled']:
   with self.tx() as c:
    current=c.execute('SELECT * FROM group_operations WHERE opid=?',(opid,)).fetchone()
    if current and not current['reconciled']:
     c.execute('UPDATE authority_groups SET reserved=reserved-?,spent=spent+? WHERE id=?',(current['amount'],current['amount'] if outcome=='CONFIRMED' else 0,current['group_id']));c.execute('UPDATE group_operations SET reconciled=1 WHERE opid=?',(opid,));self.event(c,'group_reconcile',{'id':opid,'outcome':outcome})
  return result
 def stage_relaxation(self,mid,field,new_value,proposed_by,delay=3600):
  if field not in ('per_action_cap','window_cap'):raise Denied('unsupported relaxation')
  self._bounded(new_value,field)
  if type(delay) not in (int,float) or isinstance(delay,bool) or not math.isfinite(delay) or not 60<=delay<=604800:raise Denied('delay must be 60 seconds to 7 days')
  rid=uuid.uuid4().hex
  with self.tx() as c:
   x=c.execute('SELECT * FROM mandate_controls WHERE mid=?',(mid,)).fetchone()
   if not x or new_value<=x[field]:raise Denied('only an increase is a staged relaxation')
   c.execute("INSERT INTO staged_relaxations VALUES(?,?,?,?,?,NULL,?,'PENDING')",(rid,mid,field,new_value,proposed_by,time.time()+delay));self.event(c,'relaxation_staged',{'id':rid,'field':field})
  return rid
 def approve_relaxation(self,rid,approver):
  with self.tx() as c:
   x=c.execute('SELECT * FROM staged_relaxations WHERE id=?',(rid,)).fetchone()
   if not x or x['status']!='PENDING' or x['proposed_by']==approver:raise Denied('independent relaxation approval required')
   c.execute("UPDATE staged_relaxations SET approved_by=?,status='APPROVED' WHERE id=?",(approver,rid));self.event(c,'relaxation_approved',{'id':rid})
 def activate_relaxation(self,rid):
  with self.tx() as c:
   x=c.execute('SELECT * FROM staged_relaxations WHERE id=?',(rid,)).fetchone()
   if not x or x['status']!='APPROVED' or x['not_before']>time.time():raise Denied('relaxation not ready')
   c.execute(f"UPDATE mandate_controls SET {x['field']}=? WHERE mid=?",(x['new_value'],x['mid']));c.execute("UPDATE staged_relaxations SET status='ACTIVE' WHERE id=?",(rid,));self.event(c,'relaxation_activated',{'id':rid,'field':x['field']})
 def tighten(self,mid,field,new_value,actor):
  if field not in ('per_action_cap','window_cap'):raise Denied('unsupported tightening')
  self._bounded(new_value,field)
  with self.tx() as c:
   x=c.execute('SELECT * FROM mandate_controls WHERE mid=?',(mid,)).fetchone()
   if not x or new_value>=x[field]:raise Denied('tightening must lower the limit')
   c.execute(f'UPDATE mandate_controls SET {field}=? WHERE mid=?',(new_value,mid));self.event(c,'limit_tightened',{'id':mid,'field':field,'actor':actor})
 def controls_snapshot(self):
  with self.tx() as c:
   ts=('authority_groups','mandate_controls','credential_handles','deny_entries','staged_relaxations','checkpoints','group_operations')
   return {t:[dict(r) for r in c.execute(f'SELECT * FROM {t} ORDER BY 1')] for t in ts}
