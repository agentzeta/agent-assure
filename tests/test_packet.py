import unittest,tempfile,os,json
from agentassure.core import Engine
from agentassure.evidence import build_packet
class PacketTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.e=Engine(os.path.join(self.t.name,'a.db'));self.m=self.e.mandate('org','agent','v1','pay','pay',100,currency='USD');self.i=dict(org='org',agent='agent',version='v1',resource='pay',operation='pay',amount=60,currency='USD',beneficiary='PRIVATE_BENEFICIARY',nonce='1');self.a=self.e.approve(self.m,self.i,'PRIVATE_APPROVER');self.e.dispatch(self.m,self.i,self.a,'obligation-1',1)
 def tearDown(self):self.t.cleanup()
 def pack(self):return build_packet(self.e,'risk-review@example.invalid')
 def test_all_fields(self):
  required={'obligation_id','observation_source','observed_at','policy_epoch_at_dispatch','declared_version','measured_identity_assurance','intent_digest','provider_operation_id','finality_basis','unresolved_exposure','evidence_gaps','retention_policy','export_recipient'}
  self.assertTrue(required<=set(self.pack()['records'][0]))
 def test_epoch_survives_rotation(self):
  self.e.rotate(self.m,version='v2');r=self.pack()['records'][0];self.assertEqual(r['policy_epoch_at_dispatch'],1);self.assertEqual(r['declared_version'],'v1')
 def test_unknown_reserves(self):self.assertEqual(self.pack()['records'][0]['unresolved_exposure']['amount_minor'],60)
 def test_confirmed_not_covered(self):
  self.e.reconcile('obligation-1','CONFIRMED','PRIVATE_RECEIPT');p=self.pack();self.assertEqual(p['records'][0]['unresolved_exposure']['amount_minor'],0);self.assertEqual(p['claims_review']['policy_response']['status'],'NOT_ASSESSED')
 def test_redaction(self):
  self.e.reconcile('obligation-1','CONFIRMED','PRIVATE_RECEIPT');s=json.dumps(self.pack());self.assertNotIn('PRIVATE_',s)
 def test_retention_not_claimed(self):self.assertFalse(self.pack()['retention_enforced'])
 def test_no_recipient(self):
  with self.assertRaises(ValueError):build_packet(self.e,'')
 def test_bad_retention(self):
  for d in [0,366,True]:
   with self.assertRaises(ValueError):build_packet(self.e,'r',d)
 def test_not_measured(self):self.assertEqual(self.pack()['records'][0]['measured_identity_assurance'],'NOT_MEASURED')
 def test_provider_observation(self):
  self.e.reconcile('obligation-1','CONFIRMED','r',observation_source='simulated_adapter',provider_operation_id='sim-1',finality_basis='simulated_confirmation');self.assertEqual(self.pack()['records'][0]['provider_operation_id'],'sim-1')
 def test_cannot_claim_verified_source(self):
  with self.assertRaises(ValueError):self.e.reconcile('obligation-1','CONFIRMED','r',observation_source='independent_verified')
 def test_restart(self):self.e=Engine(self.e.path);self.assertEqual(self.pack()['records'][0]['policy_epoch_at_dispatch'],1)
