import unittest,tempfile,os,concurrent.futures
from agentassure.core import Engine,Denied
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.e=Engine(os.path.join(self.tmp.name,'db'))
        self.m=self.e.mandate('org','agent','v1','invoice','pay',100)
        self.i=dict(org='org',agent='agent',version='v1',resource='invoice',operation='pay',amount=60,beneficiary='vendor',currency='INR',nonce='one')
        self.a=self.e.approve(self.m,self.i,'human')
    def tearDown(self):self.tmp.cleanup()
    def send(self,**kw):return self.e.dispatch(self.m,kw.get('intent',self.i),self.a,kw.get('opid','op'),kw.get('fence',1))
    def test_happy(self):self.assertEqual(self.send()['status'],'UNKNOWN')
    def test_modified_intent(self):
        with self.assertRaises(Denied):self.send(intent={**self.i,'beneficiary':'attacker'})
    def test_version_change(self):
        self.e.rotate(self.m,'v2')
        with self.assertRaises(Denied):self.send()
    def test_revoke(self):
        self.e.rotate(self.m,revoke=True)
        with self.assertRaises(Denied):self.send()
    def test_fence(self):
        with self.assertRaises(Denied):self.send(fence=0)
    def test_idempotency(self):self.assertEqual(self.send(),self.send())
    def test_new_id_same_intent(self):
        self.send()
        with self.assertRaises(Denied):self.send(opid='new')
    def test_unknown_holds_reserve(self):
        self.send();self.assertEqual(self.e.snapshot()['mandates'][0]['reserved'],60)
    def test_reconcile_after_revoke(self):
        self.send();self.e.rotate(self.m,revoke=True);self.e.reconcile('op','CONFIRMED','sim-receipt')
        m=self.e.snapshot()['mandates'][0];self.assertEqual((m['reserved'],m['spent']),(0,60))
    def test_failed_releases(self):
        self.send();self.e.reconcile('op','FAILED','sim-fail');self.assertEqual(self.e.snapshot()['mandates'][0]['reserved'],0)
    def test_terminal_conflict(self):
        self.send();self.e.reconcile('op','FAILED','r')
        with self.assertRaises(Denied):self.e.reconcile('op','CONFIRMED','r2')
    def test_cross_org(self):
        with self.assertRaises(Denied):self.send(intent={**self.i,'org':'other'})
    def test_self_approval(self):
        with self.assertRaises(Denied):self.e.approve(self.m,self.i,'agent')
    def test_expiry(self):
        with self.assertRaises(Denied):self.e.approve(self.m,self.i,'human',ttl=-1)
    def test_bool_amount(self):
        with self.assertRaises(Denied):self.e.approve(self.m,{**self.i,'amount':True},'human')
    def test_restart(self):
        self.send();self.e=Engine(self.e.path);self.assertEqual(self.send()['status'],'UNKNOWN')
    def test_hash_chain(self):self.assertTrue(self.e.verify())
    def test_tamper(self):
        with self.e.tx() as c:c.execute("UPDATE events SET body='{}' WHERE seq=1")
        self.assertFalse(self.e.verify())
    def test_concurrent_capacity(self):
        j={**self.i,'nonce':'two'};a2=self.e.approve(self.m,j,'human')
        def go(t):
            try:self.e.dispatch(self.m,t[0],t[1],t[2],1);return True
            except Denied:return False
        with concurrent.futures.ThreadPoolExecutor() as pool:r=list(pool.map(go,[(self.i,self.a,'op1'),(j,a2,'op2')]))
        self.assertEqual(sum(r),1)
if __name__=='__main__':unittest.main()
