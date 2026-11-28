import unittest,tempfile,os,sqlite3
from unittest.mock import patch
from agentassure.core import Engine,Denied
from agentassure.evidence import export_pack
class Hardening(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.e=Engine(os.path.join(self.t.name,'d'));self.m=self.e.mandate('o','a','v','r','pay',100,currency='USD')
  self.i=dict(org='o',agent='a',version='v',resource='r',operation='pay',amount=60,beneficiary='SECRET_ACCOUNT',currency='USD',nonce='one');self.a=self.e.approve(self.m,self.i,'h')
 def tearDown(self):self.t.cleanup()
 def send(self,fence=1):return self.e.dispatch(self.m,self.i,self.a,'op',fence)
 def test_currency(self):
  with self.assertRaises(Denied):self.e.approve(self.m,{**self.i,'currency':'EUR'},'h')
 def test_nan_ttl(self):
  for x in [float('nan'),float('inf'),True]:
   with self.assertRaises(Denied):self.e.approve(self.m,self.i,'h',ttl=x)
 def test_mandate_expiry(self):
  with patch('agentassure.core.time.time',return_value=10**12):
   with self.assertRaises(Denied):self.send()
 def test_future_fence(self):
  with self.assertRaises(Denied):self.send(2)
 def test_boolean_fence(self):
  with self.assertRaises(Denied):self.send(True)
 def test_receipt_conflict(self):
  self.send();self.e.reconcile('op','CONFIRMED','r')
  with self.assertRaises(Denied):self.e.reconcile('op','CONFIRMED','other')
 def test_new_approval_same_intent(self):
  self.send();a=self.e.approve(self.m,self.i,'h')
  with self.assertRaises(Denied):self.e.dispatch(self.m,self.i,a,'another',1)
 def test_repeated_reconcile(self):
  self.send();self.e.reconcile('op','CONFIRMED','r');self.e.reconcile('op','CONFIRMED','r')
  m=self.e.snapshot()['mandates'][0];self.assertEqual((m['reserved'],m['spent']),(0,60))
 def test_export_redacted(self):
  self.send();p=export_pack(self.e);self.assertNotIn('SECRET_ACCOUNT',str(p));self.assertFalse(p['independent_anchor']);self.assertEqual(p['exposure_by_currency']['USD']['reserved_minor'],60)
 def test_cross_currency_totals(self):
  self.e.mandate('o','a','v','r','pay',999,currency='EUR');self.send();self.assertEqual(set(export_pack(self.e)['exposure_by_currency']),{'USD','EUR'})
 def test_large_amount(self):
  with self.assertRaises(Denied):self.e.approve(self.m,{**self.i,'amount':2**63},'h')
 def test_rotation_type(self):
  with self.assertRaises(Denied):self.e.rotate(self.m,revoke='false')
 def test_deleted_middle_event(self):
  self.send()
  with self.e.tx() as c:c.execute('DELETE FROM events WHERE seq=2')
  self.assertFalse(self.e.verify())
