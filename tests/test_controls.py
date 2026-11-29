import os,tempfile,unittest,concurrent.futures
from unittest.mock import patch
from agentassure.controls import GovernedEngine
from agentassure.core import Denied
class Controls(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.e=GovernedEngine(os.path.join(self.t.name,'db'));self.e.register_credential_handle('vault:payments');self.g=self.e.authority_group('org',100,'USD');self.manager=self.mk('manager',100,60,100);self.worker=self.mk('worker',100,60,70)
 def tearDown(self):self.t.cleanup()
 def mk(self,a,c,p,w):return self.e.governed_mandate('org',a,'v1','invoice','pay',c,self.g,'vault:payments',p,3600,w,'USD')
 def i(self,a,n,k,b='vendor'):return dict(org='org',agent=a,version='v1',resource='invoice',operation='pay',amount=n,beneficiary=b,currency='USD',nonce=k)
 def send(self,m,i,o):return self.e.dispatch(m,i,self.e.approve(m,i,'reviewer',principal='risk'),o,1)
 def test_group_capacity(self):
  self.send(self.manager,self.i('manager',60,'m'),'m')
  with self.assertRaisesRegex(Denied,'group capacity'):self.send(self.worker,self.i('worker',50,'w'),'w')
 def test_group_release(self):self.send(self.manager,self.i('manager',60,'m'),'m');self.e.reconcile('m','FAILED','r');self.send(self.worker,self.i('worker',50,'w'),'w');self.assertEqual(self.e.controls_snapshot()['authority_groups'][0]['reserved'],50)
 def test_per_action(self):
  with self.assertRaisesRegex(Denied,'per-action'):self.send(self.worker,self.i('worker',61,'x'),'x')
 def test_rolling(self):
  self.send(self.worker,self.i('worker',40,'a'),'a')
  with self.assertRaisesRegex(Denied,'rolling'):self.send(self.worker,self.i('worker',40,'b'),'b')
 def test_deny(self):
  self.e.add_deny_entry('beneficiary','blocked','screen','risk')
  with self.assertRaisesRegex(Denied,'deny'):self.send(self.worker,self.i('worker',10,'a','blocked'),'a')
 def test_appeal(self):
  x=self.e.add_deny_entry('beneficiary','blocked','screen','risk');self.e.appeal_deny_entry(x,'false positive');self.e.resolve_deny_entry(x,False,'reviewer');self.send(self.worker,self.i('worker',10,'a','blocked'),'a')
 def test_self_checkpoint(self):
  with self.assertRaises(Denied):self.e.approve(self.worker,self.i('worker',10,'a'),'worker')
 def test_disabled_credential(self):
  with self.e.tx() as c:c.execute('UPDATE credential_handles SET enabled=0')
  with self.assertRaisesRegex(Denied,'credential'):self.send(self.worker,self.i('worker',10,'a'),'a')
 def test_relaxation(self):
  r=self.e.stage_relaxation(self.worker,'per_action_cap',70,'p',60)
  with self.assertRaises(Denied):self.e.approve_relaxation(r,'p')
  self.e.approve_relaxation(r,'q')
  with self.assertRaises(Denied):self.e.activate_relaxation(r)
  with patch('agentassure.controls.time.time',return_value=10**12):self.e.activate_relaxation(r)
  rows={x['mid']:x for x in self.e.controls_snapshot()['mandate_controls']};self.assertEqual(rows[self.worker]['per_action_cap'],70)
 def test_tighten(self):
  self.e.tighten(self.worker,'per_action_cap',20,'risk')
  with self.assertRaisesRegex(Denied,'per-action'):self.send(self.worker,self.i('worker',30,'a'),'a')
 def test_retry(self):
  i=self.i('worker',30,'a');a=self.e.approve(self.worker,i,'reviewer');self.e.dispatch(self.worker,i,a,'a',1);self.e.dispatch(self.worker,i,a,'a',1);self.assertEqual(self.e.controls_snapshot()['authority_groups'][0]['reserved'],30)
 def test_concurrent_workers_cannot_exceed_group(self):
  i1=self.i('manager',60,'a');i2=self.i('worker',60,'b');a1=self.e.approve(self.manager,i1,'r1');a2=self.e.approve(self.worker,i2,'r2')
  def send(args):
   try:self.e.dispatch(*args);return True
   except Denied:return False
  with concurrent.futures.ThreadPoolExecutor() as pool:results=list(pool.map(send,[(self.manager,i1,a1,'a',1),(self.worker,i2,a2,'b',1)]))
  self.assertEqual(sum(results),1)
if __name__=='__main__':unittest.main()
